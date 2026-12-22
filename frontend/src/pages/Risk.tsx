import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { Assessment, Page } from "@/types";
import { Button, EmptyState, ErrorState, Field, Loading, Mono, PageHeader, Panel, Select, StatusBadge, SummaryStrip } from "@/components/ui";
import { DataTable } from "@/components/DataTable";

interface Ruleset {
  version: string;
  sha256: string;
  thresholds_note: string;
  rules: { code: string; category: string; weight: number; title: string; explain: string }[];
}

const OBS = ["NOT_APPLICABLE", "OBSERVED", "POSSIBLE", "REQUIRES_VERIFICATION", "NOT_ESTABLISHED"] as const;

export default function Risk() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [scoreType, setScoreType] = useState<"PAYMENT" | "WEBSITE">("PAYMENT");
  const [targetRef, setTargetRef] = useState("");
  const [obs, setObs] = useState<Record<string, string>>({});
  const [sel, setSel] = useState<Assessment | null>(null);

  const rules = useQuery({ queryKey: ["rules", scoreType], queryFn: () => api<Ruleset>(`/risk/rules?score_type=${scoreType}`) });
  const list = useQuery({ queryKey: ["risk"], queryFn: () => api<Page<Assessment>>("/risk?page_size=50") });

  const run = useMutation({
    mutationFn: () => post<Assessment>("/risk/assess", {
      target_type: "DOMAIN",
      target_ref: targetRef.trim(),
      score_type: scoreType,
      observations: Object.fromEntries(Object.entries(obs).filter(([, v]) => v !== "NOT_APPLICABLE").map(([k, status]) => [k, { status }])),
    }),
    onSuccess: (a) => { setSel(a); setTargetRef(""); setObs({}); qc.invalidateQueries({ queryKey: ["risk"] }); qc.invalidateQueries({ queryKey: ["metrics"] }); },
  });

  function submit(e: FormEvent) {
    e.preventDefault();
    if (targetRef.trim()) run.mutate();
  }

  return (
    <div>
      <PageHeader title="Risk Assessments" description="Explainable YAML rule scoring. Zero applicable criteria returns NOT ASSESSED, never zero risk." />

      {list.data && (
        <SummaryStrip items={[
          { label: "Total assessments", value: list.data.total },
          { label: "Critical / High", value: list.data.items.filter((a) => a.level === "CRITICAL" || a.level === "HIGH").length, tone: "risk" },
          { label: "Medium risk", value: list.data.items.filter((a) => a.level === "MEDIUM").length, tone: "warn" },
          { label: "Low / Not assessed", value: list.data.items.filter((a) => a.level === "LOW" || a.level === "NOT_ASSESSED").length, tone: "info" },
        ]} />
      )}

      {can("ANALYST", "ADMIN") && rules.data && (
        <Panel title={`New ${scoreType.toLowerCase()} risk assessment · ${rules.data.version}`} className="mb-6">
          <p className="text-xs text-warn mb-4">{rules.data.thresholds_note}</p>
          <form onSubmit={submit} className="space-y-4">
            <div className="grid sm:grid-cols-[200px_1fr] gap-3">
              <Select label="Score type" value={scoreType} onChange={(e) => { setScoreType(e.target.value as "PAYMENT" | "WEBSITE"); setObs({}); }}>
                <option value="PAYMENT">Payment Risk (16 flags)</option>
                <option value="WEBSITE">Website Risk (10 rules)</option>
              </Select>
              <Field label="Target domain / URL / indicator" value={targetRef} onChange={(e) => setTargetRef(e.target.value)} placeholder="e.g. quick-loan-approve.xyz" required />
            </div>
            <div className="grid sm:grid-cols-2 gap-2.5 max-h-80 overflow-y-auto pr-1">
              {rules.data.rules.map((r) => (
                <div key={r.code} className="rounded border border-line p-2.5 text-xs space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono font-medium">{r.code}</span>
                    <span className="text-muted">{r.category} · w={r.weight}</span>
                  </div>
                  <p className="text-ink-2">{r.title}</p>
                  <select aria-label={`${r.code} status`} value={obs[r.code] ?? "NOT_APPLICABLE"} onChange={(e) => setObs((p) => ({ ...p, [r.code]: e.target.value }))}
                    className="w-full rounded border border-line-2 bg-paper px-2 py-1.5 text-xs">
                    {OBS.map((o) => <option key={o} value={o}>{o.replaceAll("_", " ")}</option>)}
                  </select>
                </div>
              ))}
            </div>
            {run.error && <ErrorState error={run.error} />}
            <Button type="submit" disabled={run.isPending}>{run.isPending ? "Calculating…" : "Calculate & save score"}</Button>
          </form>
        </Panel>
      )}

      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : !list.data?.items.length ? (
        <EmptyState title="No risk assessments yet" body="Analysts can create an explainable payment or website risk assessment above." />
      ) : (
        <DataTable
          caption="Risk assessments"
          rows={list.data.items}
          rowKey={(a) => a.id}
          onRow={setSel}
          cols={[
            { key: "ref", header: "Target", primary: true, cell: (a) => <Mono>{a.target_ref}</Mono> },
            { key: "type", header: "Score", cell: (a) => a.score_type },
            { key: "lvl", header: "Level", cell: (a) => <StatusBadge value={a.level} /> },
            { key: "pct", header: "Percentage", className: "num", cell: (a) => a.percentage === null ? "—" : `${a.percentage}%` },
            { key: "cnt", header: "Flags", className: "num", cell: (a) => `${a.triggered_count}/${a.applicable_count}` },
            { key: "ver", header: "Ruleset", cell: (a) => <Mono className="text-xs">{a.ruleset_version}</Mono> },
          ]}
        />
      )}

      {sel && (
        <Panel title={`Score breakdown · ${sel.target_ref}`} className="mt-6" action={<Button variant="ghost" onClick={() => setSel(null)}>Close</Button>}>
          <div className="space-y-2 mb-4">
            <div className="flex flex-wrap items-center gap-4 text-sm">
              <StatusBadge value={sel.level} />
              <span className="num font-semibold text-lg">{sel.percentage === null ? "NOT ASSESSED" : `${sel.percentage}%`}</span>
              <span className="text-xs text-muted num">Weight {sel.weighted_score} / {sel.total_applicable_weight} · Ruleset {sel.ruleset_version}</span>
            </div>
            {sel.percentage !== null && (
              <div className="h-2.5 w-full rounded-full bg-paper overflow-hidden" aria-label={`Risk ${sel.percentage}%`}>
                <div className={`h-full rounded-full ${sel.percentage >= 50 ? "bg-risk" : sel.percentage >= 25 ? "bg-warn" : "bg-ok"}`} style={{ width: `${sel.percentage}%` }} />
              </div>
            )}
          </div>
          <ul className="divide-y divide-line text-sm">
            {sel.flags.filter((f) => f.status !== "NOT_APPLICABLE").map((f) => (
              <li key={f.rule_code} className="py-2.5 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <span className="font-mono text-xs font-semibold mr-2">{f.rule_code}</span>
                  <span>{f.title}</span>
                  <p className="text-xs text-muted mt-0.5">{f.explanation}</p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="text-xs text-muted num">w={f.weight}×{f.category_weight}</span>
                  <StatusBadge value={f.status} />
                </div>
              </li>
            ))}
          </ul>
        </Panel>
      )}
    </div>
  );
}
