import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ArrowRight, Upload, UserCheck, Fingerprint, ShieldAlert, X } from "lucide-react";
import { api } from "@/services/api";
import type { Batch, Metrics, Page } from "@/types";
import { Button, Loading, ErrorState, PageHeader, Panel, Select, StatusBadge } from "@/components/ui";

const TYPES = ["", "URL", "DOMAIN", "UPI", "PHONE", "EMAIL", "TELEGRAM", "WHATSAPP", "INSTAGRAM", "FACEBOOK", "CRYPTO_WALLET"];
const STATUSES = ["", "NEW", "PREVIOUSLY_REPORTED", "BLACKLISTED_CONFIRMED", "SUSPECTED", "REPORTED", "WHITELISTED", "NOT_FOUND"];

function Stat({ label, value, sub, tone }: { label: string; value: number | string; sub?: string; tone?: "risk" | "warn" | "ok" }) {
  const accent = tone === "risk" ? "border-l-risk" : tone === "warn" ? "border-l-warn" : tone === "ok" ? "border-l-ok" : "border-l-ink";
  return (
    <div className={`rounded-lg border border-line border-l-4 ${accent} bg-surface p-3.5 sm:p-4`}>
      <p className="text-xs font-medium text-muted truncate">{label}</p>
      <p className="mt-1 text-2xl sm:text-3xl font-semibold tracking-tight num">{value}</p>
      {sub && <p className="mt-0.5 text-xs text-muted truncate">{sub}</p>}
    </div>
  );
}

export default function Dashboard() {
  const [batchId, setBatchId] = useState("");
  const [indType, setIndType] = useState("");
  const [intelStatus, setIntelStatus] = useState("");

  const qs = new URLSearchParams({
    ...(batchId && { batch_id: batchId }),
    ...(indType && { indicator_type: indType }),
    ...(intelStatus && { intel_status: intelStatus }),
  }).toString();

  const batches = useQuery({ queryKey: ["imports-mini"], queryFn: () => api<Page<Batch>>("/imports?page_size=25") });
  const { data: m, isLoading, error } = useQuery({
    queryKey: ["metrics", batchId, indType, intelStatus],
    queryFn: () => api<Metrics>(`/dashboard/metrics${qs ? `?${qs}` : ""}`),
  });
  if (isLoading) return <Loading />;
  if (error || !m) return <ErrorState error={error} />;

  const hasFilters = !!(batchId || indType || intelStatus);

  const verifiedTotal = Object.values(m.verification_outcomes).reduce((a, b) => a + b, 0);
  const typeChart = Object.entries(m.by_type)
    .map(([name, count]) => ({ name, count }))
    .sort((a, b) => b.count - a.count);
  const totalStatus = Object.values(m.by_status).reduce((a, b) => a + b, 0) || 1;

  return (
    <div className="space-y-5">
      <PageHeader
        title="Operational Overview"
        description="Live metrics computed from stored SQLite records. Every indicator traces to its complaint source."
        actions={
          <>
            <Link to="/imports" className="inline-flex items-center justify-center gap-1.5 rounded-md border border-signal bg-signal text-signal-ink px-4 min-h-11 lg:min-h-9 text-sm font-medium">
              <Upload size={15} /> Upload NCRP
            </Link>
            <Link to="/verification" className="inline-flex items-center justify-center gap-1.5 rounded-md border border-line-2 bg-surface text-ink px-4 min-h-11 lg:min-h-9 text-sm font-medium">
              <UserCheck size={15} /> Verify ({m.pending_reviews})
            </Link>
          </>
        }
      />

      {/* Operational Filter Bar (Spec M2) */}
      <div className="rounded-lg border border-line bg-surface p-3 grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-[1fr_1fr_1fr_auto] gap-3 items-end">
        <Select label="Import batch" value={batchId} onChange={(e) => setBatchId(e.target.value)}>
          <option value="">All batches</option>
          {batches.data?.items.map((b) => <option key={b.id} value={b.id}>{b.filename} ({b.rows_accepted})</option>)}
        </Select>
        <Select label="Indicator type" value={indType} onChange={(e) => setIndType(e.target.value)}>
          {TYPES.map((t) => <option key={t} value={t}>{t || "All types"}</option>)}
        </Select>
        <Select label="Intelligence status" value={intelStatus} onChange={(e) => setIntelStatus(e.target.value)}>
          {STATUSES.map((s) => <option key={s} value={s}>{s ? s.replaceAll("_", " ") : "All statuses"}</option>)}
        </Select>
        {hasFilters && (
          <Button variant="secondary" onClick={() => { setBatchId(""); setIndType(""); setIntelStatus(""); }}>
            <X size={14} aria-hidden="true" /> Clear
          </Button>
        )}
      </div>

      {/* Primary KPI Grid: 2-col on mobile, 4-col on desktop */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <Stat label="Complaints imported" value={m.complaints} sub={`${m.batches} batch(es)`} />
        <Stat label="Indicators extracted" value={m.indicators} sub={`${m.unique_domains} domains · ${m.urls} URLs`} />
        <Stat label="Pending verification" value={m.pending_reviews} sub={`${verifiedTotal} reviewed`} tone={m.pending_reviews > 0 ? "warn" : "ok"} />
        <Stat label="Confirmed blacklist" value={m.blacklist_confirmed} sub={`${m.suspected} suspected/reported`} tone={m.blacklist_confirmed > 0 ? "risk" : undefined} />
        <Stat label="New indicators" value={m.new_indicators} sub={`${m.previously_reported} repeat`} />
        <Stat label="High / Critical risk" value={m.high_critical} tone={m.high_critical > 0 ? "risk" : undefined} />
        <Stat label="Website captures" value={`${m.captures_ok} / ${m.captures_ok + m.captures_failed}`} sub={`${m.captures_failed} failed/offline`} />
        <Stat label="Monitoring & alerts" value={m.under_monitoring} sub={`${m.alerts_open} open alert(s)`} />
      </div>

      {/* Quick Action Strip for Mobile / Field Officers */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <Link to="/indicators" className="group flex items-center justify-between rounded-lg border border-line bg-surface p-3.5 hover:border-ink transition-colors">
          <div className="flex items-center gap-3 min-w-0">
            <span className="grid size-9 place-items-center rounded-md bg-paper text-ink shrink-0"><Fingerprint size={18} /></span>
            <div className="min-w-0"><p className="text-sm font-semibold">Indicator Explorer</p><p className="text-xs text-muted truncate">Search & correlate {m.indicators} indicators</p></div>
          </div>
          <ArrowRight size={16} className="text-muted group-hover:text-ink shrink-0" />
        </Link>
        <Link to="/risk" className="group flex items-center justify-between rounded-lg border border-line bg-surface p-3.5 hover:border-ink transition-colors">
          <div className="flex items-center gap-3 min-w-0">
            <span className="grid size-9 place-items-center rounded-md bg-risk-soft text-risk shrink-0"><ShieldAlert size={18} /></span>
            <div className="min-w-0"><p className="text-sm font-semibold">Risk Scoring</p><p className="text-xs text-muted truncate">16 payment + 10 website rules</p></div>
          </div>
          <ArrowRight size={16} className="text-muted group-hover:text-ink shrink-0" />
        </Link>
        <Link to="/verification" className="group flex items-center justify-between rounded-lg border border-line bg-surface p-3.5 hover:border-ink transition-colors">
          <div className="flex items-center gap-3 min-w-0">
            <span className="grid size-9 place-items-center rounded-md bg-signal-soft text-signal-ink shrink-0"><UserCheck size={18} /></span>
            <div className="min-w-0"><p className="text-sm font-semibold">Human Verification</p><p className="text-xs text-muted truncate">{m.pending_reviews} awaiting reviewer action</p></div>
          </div>
          <ArrowRight size={16} className="text-muted group-hover:text-ink shrink-0" />
        </Link>
      </div>

      {/* Charts & Breakdown */}
      <div className="grid lg:grid-cols-2 gap-4">
        <Panel title="Indicators by type">
          {typeChart.length === 0 ? <p className="text-sm text-muted">No indicators extracted yet.</p> : (
            <div className="h-60 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={typeChart} margin={{ top: 8, right: 12, left: -16, bottom: 24 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#dedfdb" vertical={false} />
                  <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#3a3d42" }} angle={-25} textAnchor="end" interval={0} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "#62666e" }} />
                  <Tooltip contentStyle={{ borderRadius: 6, border: "1px solid #dedfdb", fontSize: 12 }} />
                  <Bar dataKey="count" fill="#111214" radius={[4, 4, 0, 0]} maxBarSize={36} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </Panel>

        <Panel title="Intelligence status distribution">
          {Object.keys(m.by_status).length === 0 ? <p className="text-sm text-muted">No status data yet.</p> : (
            <div className="space-y-3">
              {Object.entries(m.by_status).sort((a, b) => b[1] - a[1]).map(([k, v]) => {
                const pct = Math.round((v / totalStatus) * 100);
                return (
                  <div key={k} className="space-y-1">
                    <div className="flex items-center justify-between gap-2 text-sm">
                      <StatusBadge value={k} />
                      <span className="text-xs text-muted num"><strong className="text-ink">{v}</strong> ({pct}%)</span>
                    </div>
                    <div className="h-2 w-full rounded-full bg-paper overflow-hidden">
                      <div className="h-full rounded-full bg-ink" style={{ width: `${pct}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </Panel>
      </div>

      <Panel title="Recent audit activity" action={<Link to="/audit" className="text-xs font-medium text-info hover:underline">Full audit trail</Link>}>
        <ul className="divide-y divide-line text-sm">
          {m.recent_activity.map((a) => (
            <li key={a.seq} className="py-2.5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1">
              <div className="flex items-center gap-2 min-w-0">
                <span className="font-mono text-xs text-muted">#{a.seq}</span>
                <span className="font-medium truncate">{a.action}</span>
                {a.entity && <span className="text-xs text-muted">({a.entity})</span>}
              </div>
              <div className="text-xs text-muted flex gap-3">
                <span>{a.actor ?? "system"}</span>
                <span className="num">{new Date(a.at).toLocaleString()}</span>
              </div>
            </li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}
