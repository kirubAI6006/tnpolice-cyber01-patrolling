import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileDown, RefreshCw } from "lucide-react";
import { api, downloadBlob, post } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { Page, User } from "@/types";
import { Button, EmptyState, ErrorState, Field, Loading, Mono, PageHeader, Panel, Select, StatusBadge, SummaryStrip } from "@/components/ui";
import { DataTable } from "@/components/DataTable";

export function Domains() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [selId, setSelId] = useState<string | null>(null);
  const { data, isLoading, error } = useQuery({ queryKey: ["domains"], queryFn: () => api<Page<{ id: string; name: string; punycode: string; intel_status: string; created_at: string }>>("/domains?page_size=50") });
  const intel = useQuery({
    queryKey: ["domain-intel", selId],
    queryFn: () => api<{ records: { field: string; value: string | null; source: string; status: string }[]; shared_infrastructure: { related_domain: string; shared_field: string; shared_value: string; note: string }[] }>(`/domains/${selId}/intelligence`),
    enabled: !!selId,
  });
  const enrich = useMutation({
    mutationFn: (id: string) => post(`/domains/${id}/enrich`, {}),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["domain-intel", selId] }),
  });

  return (
    <div>
      <PageHeader title="Domains & Intelligence" description="Extracted domains with punycode normalisation. External DNS/TLS enrichment is feature-flagged and returns NOT QUERIED when offline." />
      {data && (
        <SummaryStrip items={[
          { label: "Total domains", value: data.total },
          { label: "Flagged / Suspected", value: data.items.filter((d) => ["BLACKLISTED_CONFIRMED", "SUSPECTED", "REPORTED"].includes(d.intel_status)).length, tone: "risk" },
          { label: "Unknown / Unclassified", value: data.items.filter((d) => d.intel_status === "UNKNOWN" || d.intel_status === "NEW").length, tone: "warn" },
          { label: "Whitelisted", value: data.items.filter((d) => d.intel_status === "WHITELISTED").length, tone: "ok" },
        ]} />
      )}
      {isLoading ? <Loading /> : error ? <ErrorState error={error} /> : !data?.items.length ? <EmptyState title="No domains extracted yet" /> : (
        <DataTable caption="Domains" rows={data.items} rowKey={(d) => d.id} onRow={(d) => setSelId(d.id)} cols={[
          { key: "name", header: "Domain", primary: true, cell: (d) => <Mono>{d.name}</Mono> },
          { key: "puny", header: "Punycode", cell: (d) => <Mono className="text-xs text-muted">{d.punycode}</Mono> },
          { key: "st", header: "Status", cell: (d) => <StatusBadge value={d.intel_status} /> },
          { key: "at", header: "First seen", className: "num text-xs text-muted", cell: (d) => new Date(d.created_at).toLocaleDateString() },
        ]} />
      )}
      {selId && intel.data && (
        <Panel
          title="Domain dossier & enrichment"
          className="mt-6"
          action={
            <div className="flex gap-2">
              {can("OFFICER", "ANALYST", "ADMIN") && <Button variant="secondary" onClick={() => enrich.mutate(selId)} disabled={enrich.isPending}><RefreshCw size={14} /> Run enrichment</Button>}
              <Button variant="ghost" onClick={() => setSelId(null)}>Close</Button>
            </div>
          }
        >
          <div className="grid md:grid-cols-2 gap-6 text-sm">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-muted mb-2">Intelligence records ({intel.data.records.length})</h3>
              {intel.data.records.length === 0 ? <p className="text-muted">Not enriched yet.</p> : (
                <ul className="divide-y divide-line">
                  {intel.data.records.map((r, i) => (
                    <li key={i} className="py-2 flex items-center justify-between gap-2">
                      <div><span className="font-mono text-xs font-medium">{r.field}</span><p className="text-xs text-muted">{r.value ?? "—"} ({r.source})</p></div>
                      <StatusBadge value={r.status} />
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-muted mb-2">Shared infrastructure ({intel.data.shared_infrastructure.length})</h3>
              {intel.data.shared_infrastructure.length === 0 ? <p className="text-muted">No shared IP/NS/TLS links observed.</p> : (
                <ul className="space-y-2 text-xs">
                  {intel.data.shared_infrastructure.map((s, i) => (
                    <li key={i} className="rounded border border-line p-2.5">
                      <Mono>{s.related_domain}</Mono> · {s.shared_field}: <Mono>{s.shared_value}</Mono>
                      <p className="text-muted mt-1">{s.note}</p>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </Panel>
      )}
    </div>
  );
}

interface CaptureItem {
  id: string; requested_url: string; final_url: string | null; title: string | null; visible_text: string | null;
  text_sha256: string | null; status: string; failure_code: string | null; http_status: number | null;
  screenshot_file_id: string | null; screenshot_sha256: string | null; worker_version: string | null; created_at: string;
}

export function Evidence() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [url, setUrl] = useState("");
  const [sel, setSel] = useState<CaptureItem | null>(null);
  const list = useQuery({ queryKey: ["captures"], queryFn: () => api<Page<CaptureItem>>("/captures?page_size=50") });
  const req = useMutation({
    mutationFn: () => post("/captures", { url }),
    onSuccess: () => { setUrl(""); qc.invalidateQueries({ queryKey: ["captures"] }); },
  });
  function submit(e: FormEvent) { e.preventDefault(); if (url.trim()) req.mutate(); }

  return (
    <div>
      <PageHeader title="Website Evidence" description="Passive capture only. SSRF-checked; returns NOT RUN OFFLINE when external network is disabled. Click a row to inspect hashes and text." />
      {list.data && (
        <SummaryStrip items={[
          { label: "Total captures", value: list.data.total },
          { label: "Completed", value: list.data.items.filter((c) => c.status === "DONE").length, tone: "ok" },
          { label: "Offline / Failed", value: list.data.items.filter((c) => c.status === "FAILED").length, tone: "warn" },
          { label: "Integrity hashed", value: list.data.items.filter((c) => c.text_sha256 || c.screenshot_sha256).length, tone: "info" },
        ]} />
      )}
      {can("OFFICER", "ANALYST") && (
        <Panel title="Request passive capture" className="mb-6">
          <form onSubmit={submit} className="flex flex-col sm:flex-row sm:items-end gap-3">
            <div className="flex-1"><Field label="Public URL (http/https)" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://example.com" required /></div>
            <Button type="submit" disabled={req.isPending}>Request capture</Button>
          </form>
          {req.error && <div className="mt-3"><ErrorState error={req.error} /></div>}
        </Panel>
      )}
      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : !list.data?.items.length ? (
        <EmptyState title="No capture attempts recorded" />
      ) : (
        <DataTable caption="Website captures" rows={list.data.items} rowKey={(c) => c.id} onRow={setSel} cols={[
          { key: "url", header: "Requested URL", primary: true, cell: (c) => <Mono>{c.requested_url}</Mono> },
          { key: "st", header: "Status", cell: (c) => <StatusBadge value={c.failure_code ?? c.status} /> },
          { key: "http", header: "HTTP", className: "num", cell: (c) => c.http_status ?? "—" },
          { key: "at", header: "Requested", className: "num text-xs text-muted", cell: (c) => new Date(c.created_at).toLocaleString() },
        ]} />
      )}
      {sel && (
        <Panel title="Evidence viewer (read-only, escaped text)" className="mt-6" action={<Button variant="ghost" onClick={() => setSel(null)}>Close</Button>}>
          <dl className="grid sm:grid-cols-2 gap-3 text-xs mb-4">
            <div><dt className="text-muted">Requested URL</dt><dd><Mono>{sel.requested_url}</Mono></dd></div>
            <div><dt className="text-muted">Final URL</dt><dd><Mono>{sel.final_url ?? "—"}</Mono></dd></div>
            <div><dt className="text-muted">Text SHA-256</dt><dd><Mono>{sel.text_sha256 ?? "—"}</Mono></dd></div>
            <div><dt className="text-muted">Screenshot SHA-256</dt><dd><Mono>{sel.screenshot_sha256 ?? "—"}</Mono></dd></div>
          </dl>
          {sel.visible_text && (
            <div className="rounded border border-line bg-paper p-3 text-xs font-mono whitespace-pre-wrap max-h-48 overflow-y-auto mb-4">
              {sel.visible_text}
            </div>
          )}
          {sel.screenshot_file_id && (
            <img src={`/api/v1/captures/${sel.id}/screenshot`} alt={`Captured screenshot of ${sel.requested_url}`} className="rounded border border-line max-h-96" />
          )}
        </Panel>
      )}
    </div>
  );
}

export function Reports() {
  const { can } = useAuth();
  const [err, setErr] = useState("");
  async function dlCsv() {
    setErr("");
    try { await downloadBlob("/reports/indicators.csv", "cpdi-indicators.csv"); }
    catch (e) { setErr(e instanceof Error ? e.message : "Export failed"); }
  }
  async function dlXlsx(kind: "indicators" | "complaints" | "audit") {
    setErr("");
    try { await downloadBlob(`/reports/${kind}.xlsx`, `cpdi-${kind}.xlsx`); }
    catch (e) { setErr(e instanceof Error ? e.message : "Export failed"); }
  }
  return (
    <div>
      <PageHeader title="Reports & Exports" description="Formula-injection protected CSV and XLSX exports with generation metadata and audit logging." />
      <Panel title="Available exports">
        <p className="text-sm text-muted mb-4">All exports include generation timestamp, user identity, source IDs, and the intelligence-support disclaimer.</p>
        {can("ANALYST", "SUPERVISOR", "ADMIN") ? (
          <div className="flex flex-wrap gap-2">
            <Button onClick={dlCsv}><FileDown size={16} /> Indicators (CSV)</Button>
            <Button variant="secondary" onClick={() => dlXlsx("indicators")}><FileDown size={16} /> Indicators (XLSX)</Button>
            <Button variant="secondary" onClick={() => dlXlsx("complaints")}><FileDown size={16} /> Complaints (XLSX)</Button>
            {can("SUPERVISOR", "ADMIN") && <Button variant="secondary" onClick={() => dlXlsx("audit")}><FileDown size={16} /> Audit Trail (XLSX)</Button>}
          </div>
        ) : <p className="text-xs text-muted">Requires ANALYST, SUPERVISOR, or ADMIN role.</p>}
        {err && <div className="mt-3"><ErrorState error={new Error(err)} /></div>}
      </Panel>
    </div>
  );
}

export function Admin() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [scoreType, setScoreType] = useState<"PAYMENT" | "WEBSITE">("PAYMENT");
  const [weights, setWeights] = useState<Record<string, number>>({});
  const [newVer, setNewVer] = useState("1.0.1");
  const [intelType, setIntelType] = useState("DOMAIN");
  const [intelVal, setIntelVal] = useState("");
  const [intelStatus, setIntelStatus] = useState("BLACKLISTED_CONFIRMED");

  const users = useQuery({ queryKey: ["admin-users"], queryFn: () => api<User[]>("/admin/users"), enabled: can("ADMIN") });
  const cfg = useQuery({ queryKey: ["admin-settings"], queryFn: () => api<Record<string, unknown>>("/admin/settings"), enabled: can("ADMIN") });
  const rules = useQuery({
    queryKey: ["rules", scoreType],
    queryFn: () => api<{ version: string; rules: { code: string; title: string; weight: number }[] }>(`/risk/rules?score_type=${scoreType}`),
    enabled: can("ADMIN"),
  });

  const saveRules = useMutation({
    mutationFn: () => api(`/admin/scoring-rules/${scoreType}`, {
      method: "PUT",
      body: JSON.stringify({ version: newVer, weights }),
    }),
    onSuccess: () => { setWeights({}); qc.invalidateQueries({ queryKey: ["rules", scoreType] }); },
  });
  const addIntel = useMutation({
    mutationFn: () => post("/admin/intel-records", { type: intelType, value: intelVal, status: intelStatus }),
    onSuccess: () => setIntelVal(""),
  });

  if (!can("ADMIN")) return <div><PageHeader title="Administration" /><Panel><p className="text-sm text-muted">Requires ADMIN role.</p></Panel></div>;
  return (
    <div className="space-y-6">
      <PageHeader title="Administration" description="Users, runtime flags, rule-weight configurator, and local intelligence list." />
      <div className="grid lg:grid-cols-2 gap-4">
        <Panel title="Users">
          {users.isLoading ? <Loading /> : users.data && (
            <ul className="divide-y divide-line text-sm">
              {users.data.map((u) => (
                <li key={u.id} className="py-2.5 flex items-center justify-between gap-2">
                  <div><p className="font-medium">{u.full_name}</p><Mono className="text-xs text-muted">{u.email}</Mono></div>
                  <span className="text-xs font-mono">{u.role_codes.join(", ")}</span>
                </li>
              ))}
            </ul>
          )}
        </Panel>
        <Panel title="Runtime configuration">
          {cfg.isLoading ? <Loading /> : cfg.data && (
            <dl className="divide-y divide-line text-sm">
              {Object.entries(cfg.data).map(([k, v]) => (
                <div key={k} className="py-2 flex justify-between gap-4">
                  <dt className="font-mono text-xs text-muted">{k}</dt>
                  <dd className="font-mono text-xs">{String(v)}</dd>
                </div>
              ))}
            </dl>
          )}
        </Panel>
      </div>

      <Panel title="Local intelligence / blacklist entry">
        <form onSubmit={(e) => { e.preventDefault(); if (intelVal.trim()) addIntel.mutate(); }} className="grid sm:grid-cols-4 gap-3 items-end">
          <Select label="Type" value={intelType} onChange={(e) => setIntelType(e.target.value)}>
            <option value="DOMAIN">DOMAIN</option><option value="UPI">UPI</option><option value="PHONE">PHONE</option><option value="URL">URL</option>
          </Select>
          <Field label="Value" value={intelVal} onChange={(e) => setIntelVal(e.target.value)} placeholder="scam-domain.xyz" required />
          <Select label="Status" value={intelStatus} onChange={(e) => setIntelStatus(e.target.value)}>
            <option value="BLACKLISTED_CONFIRMED">BLACKLISTED_CONFIRMED</option>
            <option value="SUSPECTED">SUSPECTED</option>
            <option value="REPORTED">REPORTED</option>
            <option value="WHITELISTED">WHITELISTED</option>
          </Select>
          <Button type="submit" disabled={addIntel.isPending}>Add intel record</Button>
        </form>
        {addIntel.isSuccess && <p className="mt-2 text-xs text-ok">Intelligence record added and audited.</p>}
      </Panel>

      {rules.data && (
        <Panel title={`Rule-weight configurator · ${rules.data.version}`}>
          <div className="flex flex-wrap items-end gap-3 mb-4">
            <Select label="Ruleset" value={scoreType} onChange={(e) => { setScoreType(e.target.value as "PAYMENT" | "WEBSITE"); setWeights({}); }}>
              <option value="PAYMENT">Payment Rules</option><option value="WEBSITE">Website Rules</option>
            </Select>
            <Field label="New version tag" value={newVer} onChange={(e) => setNewVer(e.target.value)} />
            <Button onClick={() => saveRules.mutate()} disabled={Object.keys(weights).length === 0 || saveRules.isPending}>Save audited weights</Button>
          </div>
          {saveRules.isSuccess && <p className="mb-3 text-xs text-ok">Rule weights saved & versioned in DB + YAML.</p>}
          {saveRules.error && <div className="mb-3"><ErrorState error={saveRules.error} /></div>}
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
            {rules.data.rules.map((r) => (
              <div key={r.code} className="rounded border border-line p-2.5 text-xs flex items-center justify-between gap-2">
                <div className="min-w-0"><p className="font-mono font-semibold">{r.code}</p><p className="text-muted truncate">{r.title}</p></div>
                <input type="number" step="0.5" min="0.5" max="10" aria-label={`${r.code} weight`}
                  defaultValue={r.weight}
                  onChange={(e) => setWeights((p) => ({ ...p, [r.code]: Number(e.target.value) }))}
                  className="w-16 rounded border border-line-2 px-2 py-1 text-right num" />
              </div>
            ))}
          </div>
        </Panel>
      )}
    </div>
  );
}

export function About() {
  return (
    <div className="max-w-3xl space-y-4">
      <PageHeader title="About CPDI" description="Public purpose, safeguards, and prototype limitations." />
      <Panel title="Purpose">
        <p className="text-sm leading-relaxed text-ink-2">CPDI assists authorised cyber police officers in organising complaint narratives, identifying repeated digital indicators (domains, URLs, UPI IDs, phones, handles), correlating with local intelligence, and prioritising human review.</p>
      </Panel>
      <Panel title="Safeguards & limitations">
        <ul className="list-disc pl-5 space-y-1.5 text-sm text-ink-2">
          <li>Every classification requires mandatory human verification before confirmation.</li>
          <li>Local-first storage (SQLite WAL); no complaint data uploaded to cloud AI services.</li>
          <li>External capture and enrichment are disabled by default and never submit forms, log in, or initiate payments.</li>
          <li>SHA-256 hashes prove file integrity relative to capture time, not legal admissibility or factual truth.</li>
          <li>No automated notice filing or takedown action is performed by this software.</li>
        </ul>
      </Panel>
    </div>
  );
}
