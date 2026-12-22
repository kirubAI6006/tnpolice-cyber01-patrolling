import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { Indicator, IndicatorDetail, Page } from "@/types";
import { Button, EmptyState, ErrorState, Field, Loading, Mono, PageHeader, Panel, Select, StatusBadge, SummaryStrip } from "@/components/ui";
import { DataTable, Pager } from "@/components/DataTable";

const TYPES = ["", "URL", "DOMAIN", "UPI", "PHONE", "EMAIL", "TELEGRAM", "WHATSAPP", "INSTAGRAM", "FACEBOOK", "CRYPTO_WALLET"];

export default function Indicators() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [type, setType] = useState("");
  const [q, setQ] = useState("");
  const [selId, setSelId] = useState<string | null>(null);

  const qs = new URLSearchParams({ page: String(page), page_size: "25", ...(type && { type }), ...(q && { q }) });
  const list = useQuery({ queryKey: ["indicators", page, type, q], queryFn: () => api<Page<Indicator>>(`/indicators?${qs}`) });
  const detail = useQuery({ queryKey: ["indicator", selId], queryFn: () => api<IndicatorDetail>(`/indicators/${selId}`), enabled: !!selId });

  const corr = useMutation({
    mutationFn: (id: string) => post(`/indicators/${id}/correlate`, {}),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["indicator", selId] }); qc.invalidateQueries({ queryKey: ["indicators"] }); },
  });
  const cls = useMutation({
    mutationFn: (indicator_id: string) => post("/classifications", { indicator_id }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["indicators"] }); qc.invalidateQueries({ queryKey: ["metrics"] }); },
  });
  const triage = useMutation({
    mutationFn: (id: string) => post<{ recommended_category: string; matches: number }>(`/indicators/${id}/triage`, {}),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["indicator", selId] });
      qc.invalidateQueries({ queryKey: ["indicators"] });
      qc.invalidateQueries({ queryKey: ["metrics"] });
    },
  });

  return (
    <div>
      <PageHeader title="Indicators" description="Deduplicated digital indicators with occurrence counts, local intelligence correlation, and review status." />

      {list.data && (
        <SummaryStrip items={[
          { label: "Total indicators", value: list.data.total },
          { label: "Blacklisted / Suspected", value: list.data.items.filter((i) => ["BLACKLISTED_CONFIRMED", "SUSPECTED", "REPORTED"].includes(i.intel_status)).length, tone: "risk", sub: "on current page" },
          { label: "Repeat sightings (2+)", value: list.data.items.filter((i) => i.occurrence_count >= 2).length, tone: "warn", sub: "on current page" },
          { label: "Confirmed / Benign", value: list.data.items.filter((i) => ["CONFIRMED", "BENIGN_FALSE_POSITIVE"].includes(i.review_status)).length, tone: "ok", sub: "on current page" },
        ]} />
      )}

      <div className="grid sm:grid-cols-[200px_1fr] gap-3 mb-4 max-w-2xl">
        <Select label="Type" value={type} onChange={(e) => { setType(e.target.value); setPage(1); }}>
          {TYPES.map((t) => <option key={t} value={t}>{t || "All types"}</option>)}
        </Select>
        <Field label="Search normalised value" value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} placeholder="domain, UPI, phone…" />
      </div>

      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : !list.data?.items.length ? (
        <EmptyState title="No indicators match filters" />
      ) : (
        <>
          <DataTable
            caption="Extracted indicators"
            rows={list.data.items}
            rowKey={(i) => i.id}
            onRow={(i) => setSelId(i.id)}
            cols={[
              { key: "val", header: "Value", primary: true, cell: (i) => <Mono>{i.normalised_value}</Mono> },
              { key: "type", header: "Type", cell: (i) => <span className="font-mono text-xs">{i.type}</span> },
              { key: "intel", header: "Intelligence", cell: (i) => <StatusBadge value={i.intel_status} /> },
              { key: "rev", header: "Review", cell: (i) => <StatusBadge value={i.review_status} /> },
              { key: "cnt", header: "Sightings", className: "num", cell: (i) => i.occurrence_count },
            ]}
          />
          <Pager page={list.data.page} total={list.data.total} size={list.data.page_size} onPage={setPage} />
        </>
      )}

      {selId && detail.data && (
        <Panel
          title={<Mono>{detail.data.normalised_value}</Mono>}
          className="mt-6"
          action={
            <div className="flex flex-wrap gap-2">
              {can("OFFICER", "ANALYST", "ADMIN") && (
                <>
                  <Button onClick={() => triage.mutate(selId)} disabled={triage.isPending}>{triage.isPending ? "Running…" : "Run full triage"}</Button>
                  <Button variant="secondary" onClick={() => corr.mutate(selId)} disabled={corr.isPending}>Correlate</Button>
                  <Button variant="secondary" onClick={() => cls.mutate(selId)} disabled={cls.isPending}>Classify</Button>
                </>
              )}
              <Button variant="ghost" onClick={() => setSelId(null)}>Close</Button>
            </div>
          }
        >
          {cls.isSuccess && <p className="mb-3 text-sm text-ok">Recommendation queued for Human Verification.</p>}
          {triage.data && <p className="mb-3 text-sm text-ok">Agentic triage complete: {triage.data.matches} match(es), queued as <strong>{triage.data.recommended_category}</strong> for Human Verification.</p>}
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-muted mb-2">Correlation matches ({detail.data.matches.length})</h3>
              {detail.data.matches.length === 0 ? <p className="text-sm text-muted">No matches recorded. Run correlation to check local intelligence.</p> : (
                <ul className="space-y-2 text-sm">
                  {detail.data.matches.map((m, i) => (
                    <li key={i} className="rounded border border-line p-3">
                      <div className="flex flex-wrap items-center gap-2">
                        <StatusBadge value={m.matched_status} />
                        <span className="text-xs font-mono">{m.match_type}{m.similarity ? ` (${m.similarity}%)` : ""}</span>
                      </div>
                      <p className="mt-1"><Mono>{m.matched_value}</Mono></p>
                      <p className="text-xs text-muted mt-1">{m.reason} · Source: {m.source_name} ({m.reliability})</p>
                    </li>
                  ))}
                </ul>
              )}
            </div>
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-muted mb-2">Source occurrences ({detail.data.occurrences.length})</h3>
              <ul className="space-y-2 text-xs">
                {detail.data.occurrences.map((o) => (
                  <li key={o.id} className="rounded border border-line p-3">
                    <p className="text-ink-2">…{o.excerpt}…</p>
                    <p className="mt-1 text-muted">Field: {o.source_field} · {o.method} · {Math.round(o.confidence * 100)}%</p>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </Panel>
      )}
    </div>
  );
}
