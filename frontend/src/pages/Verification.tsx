import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { Page, Recommendation } from "@/types";
import { Button, EmptyState, ErrorState, Loading, Mono, PageHeader, Panel, Select, StatusBadge, SummaryStrip } from "@/components/ui";

const ACTIONS = ["ACCEPT", "MODIFY_CATEGORY", "REJECT", "REQUIRES_FURTHER_EXAMINATION", "BENIGN_FALSE_POSITIVE"] as const;

export default function Verification() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [sel, setSel] = useState<Recommendation | null>(null);
  const [action, setAction] = useState<string>("ACCEPT");
  const [finalCat, setFinalCat] = useState("");
  const [remarks, setRemarks] = useState("");

  const queue = useQuery({ queryKey: ["verify-queue"], queryFn: () => api<Page<Recommendation>>("/verifications/queue?page_size=50"), enabled: can("ANALYST", "SUPERVISOR", "ADMIN") });
  const history = useQuery({
    queryKey: ["verifications-history"],
    queryFn: () => api<Page<{ id: string; action: string; final_category: string | null; remarks: string; created_at: string }>>("/verifications?page_size=15"),
    enabled: can("ANALYST", "SUPERVISOR", "ADMIN"),
  });
  const cats = useQuery({ queryKey: ["categories"], queryFn: () => api<string[]>("/classifications/categories") });

  const decide = useMutation({
    mutationFn: () => post("/verifications", {
      recommendation_id: sel!.id,
      action,
      final_category: action === "MODIFY_CATEGORY" ? finalCat : null,
      remarks,
    }),
    onSuccess: () => {
      setSel(null); setRemarks("");
      qc.invalidateQueries({ queryKey: ["verify-queue"] });
      qc.invalidateQueries({ queryKey: ["verifications-history"] });
      qc.invalidateQueries({ queryKey: ["metrics"] });
      qc.invalidateQueries({ queryKey: ["indicators"] });
    },
  });

  if (!can("ANALYST", "SUPERVISOR", "ADMIN")) {
    return (
      <div>
        <PageHeader title="Human Verification" />
        <Panel><p className="text-sm text-muted">Requires ANALYST or SUPERVISOR role. Officers can submit indicators for classification from the Indicators screen.</p></Panel>
      </div>
    );
  }

  function submit(e: FormEvent) {
    e.preventDefault();
    if (sel && remarks.trim().length >= 3) decide.mutate();
  }

  return (
    <div>
      <PageHeader title="Human Verification Queue" description="Mandatory human gate. AI/rule recommendations and reviewer outcomes are stored separately." />

      <SummaryStrip items={[
        { label: "Pending review", value: queue.data?.total ?? 0, tone: (queue.data?.total ?? 0) > 0 ? "warn" : "ok" },
        { label: "Reviewed total", value: history.data?.total ?? 0, tone: "info" },
        { label: "Confirmed / Modified", value: (history.data?.items ?? []).filter((h) => h.action === "ACCEPT" || h.action === "MODIFY_CATEGORY").length, tone: "ok" },
        { label: "Rejected / Benign", value: (history.data?.items ?? []).filter((h) => h.action === "REJECT" || h.action === "BENIGN_FALSE_POSITIVE").length },
      ]} />

      {queue.isLoading ? <Loading /> : queue.error ? <ErrorState error={queue.error} /> : !queue.data?.items.length ? (
        <EmptyState title="Verification queue is clear" body="Generate a classification recommendation from the Indicators screen to queue an item." />
      ) : (
        <div className="grid lg:grid-cols-[360px_1fr] gap-4">
          <ul className="space-y-2">
            {queue.data.items.map((r) => (
              <li key={r.id}>
                <button type="button" onClick={() => { setSel(r); setFinalCat(r.category); }}
                  className={`w-full text-left rounded-lg border p-3.5 bg-surface ${sel?.id === r.id ? "border-ink ring-2 ring-signal" : "border-line hover:bg-paper"}`}>
                  <div className="flex items-center justify-between gap-2">
                    <StatusBadge value={r.review_state} />
                    <span className="text-xs text-muted num">{Math.round(r.confidence * 100)}% conf.</span>
                  </div>
                  <p className="mt-2"><Mono>{r.target_ref}</Mono></p>
                  <p className="mt-1 text-xs text-muted">Recommended: <strong className="text-ink">{r.category}</strong></p>
                </button>
              </li>
            ))}
          </ul>

          {sel ? (
            <Panel title="Side-by-side verification (AI recommendation vs human decision)">
              <div className="grid xl:grid-cols-2 gap-5">
                <div className="rounded-md border border-line bg-paper p-4 text-sm space-y-2.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-semibold uppercase tracking-wide text-muted">AI / Rule Proposal</span>
                    <span className="text-xs text-muted font-mono">{sel.model_name} v{sel.model_version}</span>
                  </div>
                  <p><Mono className="font-semibold">{sel.target_ref}</Mono></p>
                  <p><strong>Category:</strong> {sel.category} ({Math.round(sel.confidence * 100)}%)</p>
                  <p className="text-xs text-ink-2 leading-relaxed">{sel.explanation}</p>
                  {sel.contradictory.length > 0 && <p className="text-xs text-warn"><strong>Contradictory:</strong> {sel.contradictory.join("; ")}</p>}
                  {sel.missing.length > 0 && <p className="text-xs text-muted"><strong>Missing:</strong> {sel.missing.join("; ")}</p>}
                </div>

                {can("ANALYST", "SUPERVISOR") ? (
                  <form onSubmit={submit} className="space-y-4">
                    <Select label="Reviewer decision" value={action} onChange={(e) => setAction(e.target.value)}>
                      {ACTIONS.map((a) => <option key={a} value={a}>{a.replaceAll("_", " ")}</option>)}
                    </Select>
                    {action === "MODIFY_CATEGORY" && cats.data && (
                      <Select label="Final category" value={finalCat} onChange={(e) => setFinalCat(e.target.value)}>
                        {cats.data.map((c) => <option key={c} value={c}>{c.replaceAll("_", " ")}</option>)}
                      </Select>
                    )}
                    <div className="space-y-1.5">
                      <label htmlFor="remarks" className="block text-sm font-medium text-ink-2">Reviewer remarks (required)</label>
                      <textarea id="remarks" rows={3} required minLength={3} value={remarks} onChange={(e) => setRemarks(e.target.value)}
                        className="w-full rounded-md border border-line-2 bg-surface p-3 text-sm" placeholder="Record reasoning and evidence references…" />
                    </div>
                    {decide.error && <ErrorState error={decide.error} />}
                    <Button type="submit" disabled={decide.isPending}>{decide.isPending ? "Recording…" : "Record human verification"}</Button>
                  </form>
                ) : <p className="text-xs text-muted">Read-only view (ANALYST or SUPERVISOR required to record decision).</p>}
              </div>
            </Panel>
          ) : (
            <Panel><EmptyState title="Select a recommendation" body="Inspect the AI evidence side-by-side before recording a reviewer decision." /></Panel>
          )}
        </div>
      )}

      {history.data && history.data.items.length > 0 && (
        <Panel title={`Verification action history (${history.data.total})`} className="mt-6">
          <ul className="divide-y divide-line text-sm">
            {history.data.items.map((h) => (
              <li key={h.id} className="py-2.5 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge value={h.action} />
                  {h.final_category && <span className="font-mono text-xs font-medium">{h.final_category}</span>}
                  <span className="text-xs text-ink-2">{h.remarks}</span>
                </div>
                <span className="text-xs text-muted num shrink-0">{new Date(h.created_at).toLocaleString()}</span>
              </li>
            ))}
          </ul>
        </Panel>
      )}
    </div>
  );
}
