import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, downloadBlob, post } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { Page } from "@/types";
import { Button, EmptyState, ErrorState, Field, Loading, Mono, PageHeader, Panel, Select, StatusBadge, SummaryStrip } from "@/components/ui";
import { DataTable } from "@/components/DataTable";
import { FileDown, BellRing, Play } from "lucide-react";

const METHODS = ["UPI", "UPI_QR", "BANK_TRANSFER", "IMPS_NEFT_RTGS", "CARD", "NET_BANKING", "PAYMENT_GATEWAY", "WALLET", "CRYPTO", "GIFT_CARD", "PAYMENT_LINK", "OTHER"];

export function Payment() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [captureId, setCaptureId] = useState("");
  const [method, setMethod] = useState("UPI");
  const [value, setValue] = useState("");
  const [context, setContext] = useState("");

  const captures = useQuery({ queryKey: ["captures"], queryFn: () => api<Page<{ id: string; requested_url: string }>>("/captures?page_size=50") });
  const list = useQuery({ queryKey: ["payments"], queryFn: () => api<Page<{ id: string; capture_id: string; method: string; value: string | null; context: string | null; created_at: string }>>("/payment/findings?page_size=50") });

  const add = useMutation({
    mutationFn: () => post("/payment/findings", { capture_id: captureId, method, value: value || null, context: context || null }),
    onSuccess: () => { setValue(""); setContext(""); qc.invalidateQueries({ queryKey: ["payments"] }); },
  });

  function submit(e: FormEvent) { e.preventDefault(); if (captureId) add.mutate(); }

  return (
    <div>
      <PageHeader title="Payment Intelligence" description="Publicly visible payment methods observed on captured pages. Never initiates any payment or transaction." />
      {list.data && (
        <SummaryStrip items={[
          { label: "Total findings", value: list.data.total },
          { label: "UPI / UPI QR", value: list.data.items.filter((p) => p.method === "UPI" || p.method === "UPI_QR").length, tone: "warn" },
          { label: "Bank / IMPS / Gateway", value: list.data.items.filter((p) => ["BANK_TRANSFER", "IMPS_NEFT_RTGS", "PAYMENT_GATEWAY"].includes(p.method)).length, tone: "info" },
          { label: "Crypto / Gift cards", value: list.data.items.filter((p) => p.method === "CRYPTO" || p.method === "GIFT_CARD").length, tone: "risk" },
        ]} />
      )}
      {can("OFFICER", "ANALYST", "ADMIN") && (
        <Panel title="Record observed payment method" className="mb-6">
          <form onSubmit={submit} className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3 items-end">
            <Select label="Linked capture" value={captureId} onChange={(e) => setCaptureId(e.target.value)} required>
              <option value="">{captures.data?.items.length ? "Select capture…" : "No captures yet — add one in Website Evidence"}</option>
              {captures.data?.items.map((c) => <option key={c.id} value={c.id}>{c.requested_url.slice(0, 48)}</option>)}
            </Select>
            <Select label="Method" value={method} onChange={(e) => setMethod(e.target.value)}>
              {METHODS.map((m) => <option key={m} value={m}>{m.replaceAll("_", " ")}</option>)}
            </Select>
            <Field label="Observed value (UPI/gateway/wallet)" value={value} onChange={(e) => setValue(e.target.value)} placeholder="e.g. pay.now@ybl" />
            <Field label="Visible page context" value={context} onChange={(e) => setContext(e.target.value)} placeholder="Checkout banner text" />
            <div className="sm:col-span-2 lg:col-span-4">
              {add.error && <div className="mb-2"><ErrorState error={add.error} /></div>}
              <Button type="submit" disabled={!captureId || add.isPending}>{add.isPending ? "Saving…" : "Record finding"}</Button>
            </div>
          </form>
        </Panel>
      )}
      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : !list.data?.items.length ? (
        <EmptyState title="No payment findings recorded" body="Request a website capture first, then log publicly visible payment elements." />
      ) : (
        <DataTable caption="Payment findings" rows={list.data.items} rowKey={(p) => p.id} cols={[
          { key: "m", header: "Method", primary: true, cell: (p) => <span className="font-mono text-xs font-medium">{p.method}</span> },
          { key: "v", header: "Value", cell: (p) => <Mono>{p.value || "—"}</Mono> },
          { key: "c", header: "Context", cell: (p) => <span className="text-xs text-ink-2">{p.context || "—"}</span> },
          { key: "at", header: "Recorded", className: "num text-xs text-muted", cell: (p) => new Date(p.created_at).toLocaleString() },
        ]} />
      )}
    </div>
  );
}

export function Notices() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [verId, setVerId] = useState("");
  const [dlErr, setDlErr] = useState("");

  const vers = useQuery({
    queryKey: ["verifications"],
    queryFn: () => api<Page<{ id: string; action: string; final_category: string | null; remarks: string; created_at: string }>>("/verifications?page_size=50"),
    enabled: can("ANALYST", "SUPERVISOR", "ADMIN"),
  });
  const list = useQuery({
    queryKey: ["notices"],
    queryFn: () => api<Page<{ id: string; verification_id: string; status: string; created_at: string }>>("/notices?page_size=50"),
    enabled: can("ANALYST", "SUPERVISOR", "ADMIN"),
  });
  const gen = useMutation({
    mutationFn: () => post("/notices", { verification_id: verId }),
    onSuccess: () => { setVerId(""); qc.invalidateQueries({ queryKey: ["notices"] }); },
  });

  async function downloadDraft(id: string, fmt: "pdf" | "docx") {
    setDlErr("");
    try { await downloadBlob(`/notices/${id}/download?format=${fmt}`, `draft-notice-${id.slice(0, 8)}.${fmt}`); }
    catch (e) { setDlErr(e instanceof Error ? e.message : "Download failed"); }
  }

  if (!can("ANALYST", "SUPERVISOR", "ADMIN")) {
    return <div><PageHeader title="Draft Notices" /><Panel><p className="text-sm text-muted">Requires ANALYST, SUPERVISOR, or ADMIN role.</p></Panel></div>;
  }

  const eligible = (vers.data?.items ?? []).filter((v) => v.action === "ACCEPT" || v.action === "MODIFY_CATEGORY");

  return (
    <div>
      <PageHeader title="Draft Notices" description="Watermarked PDF drafts generated strictly from human-verified records. Never auto-sent or auto-filed." />
      <SummaryStrip items={[
        { label: "Generated drafts", value: list.data?.total ?? 0, tone: "info" },
        { label: "Eligible verified records", value: eligible.length, tone: "ok" },
        { label: "Awaiting legal review", value: (list.data?.items ?? []).filter((n) => n.status === "DRAFT_FOR_LEGAL_REVIEW").length, tone: "warn" },
        { label: "Auto-sent", value: 0, sub: "Always 0 (manual review only)" },
      ]} />
      {can("SUPERVISOR", "ADMIN") && (
        <Panel title="Generate draft PDF (IT Act Section 79(3)(b) — requires legal review)" className="mb-6">
          <div className="flex flex-col sm:flex-row sm:items-end gap-3">
            <div className="flex-1">
              <Select label="Confirmed human verification" value={verId} onChange={(e) => setVerId(e.target.value)}>
                <option value="">Select verified record…</option>
                {eligible.map((v) => <option key={v.id} value={v.id}>{v.final_category} · {v.remarks.slice(0, 45)}</option>)}
              </Select>
            </div>
            <Button onClick={() => gen.mutate()} disabled={!verId || gen.isPending}>{gen.isPending ? "Generating…" : "Generate draft PDF"}</Button>
          </div>
          {gen.error && <div className="mt-3"><ErrorState error={gen.error} /></div>}
        </Panel>
      )}
      {dlErr && <div className="mb-3"><ErrorState error={new Error(dlErr)} /></div>}
      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : !list.data?.items.length ? (
        <EmptyState title="No draft notices generated yet" body="Confirm a recommendation in Human Verification, then generate a watermarked draft here." />
      ) : (
        <DataTable caption="Generated draft notices" rows={list.data.items} rowKey={(n) => n.id} cols={[
          { key: "id", header: "Notice ID", primary: true, cell: (n) => <Mono>{n.id.slice(0, 12)}…</Mono> },
          { key: "st", header: "Status", cell: (n) => <StatusBadge value={n.status} /> },
          { key: "at", header: "Generated", className: "num text-xs text-muted", cell: (n) => new Date(n.created_at).toLocaleString() },
          { key: "dl", header: "Draft files", cell: (n) => can("SUPERVISOR", "ADMIN") ? (
            <div className="flex gap-1.5">
              <Button variant="secondary" onClick={() => downloadDraft(n.id, "pdf")}><FileDown size={14} /> PDF</Button>
              <Button variant="secondary" onClick={() => downloadDraft(n.id, "docx")}><FileDown size={14} /> DOCX</Button>
            </div>
          ) : "—" },
        ]} />
      )}
    </div>
  );
}

export function Monitoring() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [domainId, setDomainId] = useState("");
  const [lastRun, setLastRun] = useState<{ status: string; changes: { field: string; old: string | null; new: string | null }[] } | null>(null);

  const domains = useQuery({ queryKey: ["domains"], queryFn: () => api<Page<{ id: string; name: string }>>("/domains?page_size=50") });
  const targets = useQuery({ queryKey: ["mon-targets"], queryFn: () => api<Page<{ id: string; domain_id: string; schedule_cron: string; active: boolean; created_at: string }>>("/monitoring/targets?page_size=50") });
  const alerts = useQuery({ queryKey: ["alerts"], queryFn: () => api<{ id: string; severity: string; message: string; acknowledged_by: string | null; created_at: string }[]>("/alerts") });

  const add = useMutation({
    mutationFn: () => post("/monitoring/targets", { domain_id: domainId }),
    onSuccess: () => { setDomainId(""); qc.invalidateQueries({ queryKey: ["mon-targets"] }); qc.invalidateQueries({ queryKey: ["metrics"] }); },
  });
  const run = useMutation({
    mutationFn: (id: string) => post<{ status: string; changes: { field: string; old: string | null; new: string | null }[] }>(`/monitoring/targets/${id}/run`, {}),
    onSuccess: (r) => { setLastRun(r); qc.invalidateQueries({ queryKey: ["alerts"] }); },
  });
  const ack = useMutation({
    mutationFn: (id: string) => post(`/alerts/${id}/ack`, {}),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["alerts"] }); qc.invalidateQueries({ queryKey: ["metrics"] }); },
  });

  const domMap = Object.fromEntries((domains.data?.items ?? []).map((d) => [d.id, d.name]));

  return (
    <div>
      <PageHeader title="Monitoring & Alerts" description="Track infrastructure and payment changes. Offline or failed runs are recorded explicitly and never treated as no-change." />
      <SummaryStrip items={[
        { label: "Monitored targets", value: targets.data?.total ?? 0, tone: "info" },
        { label: "Open alerts", value: (alerts.data ?? []).filter((a) => !a.acknowledged_by).length, tone: "warn" },
        { label: "High severity", value: (alerts.data ?? []).filter((a) => a.severity === "HIGH").length, tone: "risk" },
        { label: "Acknowledged", value: (alerts.data ?? []).filter((a) => !!a.acknowledged_by).length, tone: "ok" },
      ]} />
      {can("ANALYST", "SUPERVISOR", "ADMIN") && (
        <Panel title="Add domain to monitoring" className="mb-6">
          <div className="flex flex-col sm:flex-row sm:items-end gap-3">
            <div className="flex-1">
              <Select label="Domain" value={domainId} onChange={(e) => setDomainId(e.target.value)}>
                <option value="">Select domain…</option>
                {domains.data?.items.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </Select>
            </div>
            <Button onClick={() => add.mutate()} disabled={!domainId || add.isPending}>Add target</Button>
          </div>
          {add.error && <div className="mt-2"><ErrorState error={add.error} /></div>}
        </Panel>
      )}

      {lastRun && (
        <div role="status" className="mb-4 rounded-md border border-info/30 bg-info-soft p-3 text-sm text-info">
          Run status: <strong>{lastRun.status}</strong> · {lastRun.changes.length} change(s) detected.
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-4">
        <Panel title="Monitored targets">
          {targets.isLoading ? <Loading /> : !targets.data?.items.length ? <EmptyState title="No targets monitored" /> : (
            <ul className="divide-y divide-line text-sm">
              {targets.data.items.map((t) => (
                <li key={t.id} className="py-3 flex items-center justify-between gap-2">
                  <div>
                    <Mono>{domMap[t.domain_id] ?? t.domain_id.slice(0, 12)}</Mono>
                    <p className="text-xs text-muted">Schedule: {t.schedule_cron}</p>
                  </div>
                  {can("ANALYST", "SUPERVISOR", "ADMIN") && (
                    <Button variant="secondary" onClick={() => run.mutate(t.id)} disabled={run.isPending}><Play size={14} /> Run check</Button>
                  )}
                </li>
              ))}
            </ul>
          )}
        </Panel>

        <Panel title="Alerts">
          {alerts.isLoading ? <Loading /> : !alerts.data?.length ? <EmptyState title="No alerts" /> : (
            <ul className="divide-y divide-line text-sm">
              {alerts.data.map((a) => (
                <li key={a.id} className="py-3 flex items-start justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2"><BellRing size={14} /><StatusBadge value={a.severity} /></div>
                    <p>{a.message}</p>
                    <p className="text-xs text-muted num">{new Date(a.created_at).toLocaleString()}</p>
                  </div>
                  {!a.acknowledged_by && can("ANALYST", "SUPERVISOR", "ADMIN") && (
                    <Button variant="secondary" onClick={() => ack.mutate(a.id)}>Acknowledge</Button>
                  )}
                </li>
              ))}
            </ul>
          )}
        </Panel>
      </div>
    </div>
  );
}
