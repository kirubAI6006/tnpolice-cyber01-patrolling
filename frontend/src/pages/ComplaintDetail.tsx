import type { ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router";
import { ArrowLeft } from "lucide-react";
import { api } from "@/services/api";
import type { ComplaintDetail, Occurrence } from "@/types";
import { ErrorState, Loading, Mono, PageHeader, Panel, StatusBadge } from "@/components/ui";

function Highlighted({ text, spans }: { text: string; spans: Occurrence[] }) {
  const ordered = spans.filter((s) => s.start !== null && s.end !== null).sort((a, b) => a.start! - b.start!);
  const nodes: ReactNode[] = [];
  let pos = 0;
  for (const s of ordered) {
    if (s.start! < pos) continue;
    if (s.start! > pos) nodes.push(text.slice(pos, s.start!));
    nodes.push(<mark key={s.id} className="span-hit" title={`${s.method} (${Math.round(s.confidence * 100)}%)`}>{text.slice(s.start!, s.end!)}</mark>);
    pos = s.end!;
  }
  if (pos < text.length) nodes.push(text.slice(pos));
  return <p className="whitespace-pre-wrap text-sm leading-relaxed">{nodes}</p>;
}

export default function ComplaintDetailPage() {
  const { id } = useParams();
  const { data: c, isLoading, error } = useQuery({ queryKey: ["complaint", id], queryFn: () => api<ComplaintDetail>(`/complaints/${id}`) });
  if (isLoading) return <Loading />;
  if (error || !c) return <ErrorState error={error} />;

  return (
    <div>
      <Link to="/complaints" className="inline-flex items-center gap-1.5 text-sm text-muted hover:text-ink mb-3"><ArrowLeft size={16} /> Back to complaints</Link>
      <PageHeader title={`Complaint ${c.ncrp_ack_no || c.id.slice(0, 8)}`} description={`${c.district ?? "—"} · ${c.complaint_date ?? "—"} · ${c.category ?? "—"}`} />

      <div className="grid lg:grid-cols-[1fr_380px] gap-4">
        <div className="space-y-4">
          <Panel title="Crime Additional Information (source spans highlighted)">
            <Highlighted text={c.narrative || "—"} spans={c.occurrences.filter((o) => o.source_field === "narrative")} />
          </Panel>
          <Panel title="Suspect Details">
            <Highlighted text={c.suspect_details || "—"} spans={c.occurrences.filter((o) => o.source_field === "suspect_details")} />
          </Panel>
        </div>

        <Panel title={`Extracted indicators (${c.occurrences.length})`}>
          <ul className="divide-y divide-line">
            {c.occurrences.map((o) => (
              <li key={o.id} className="py-3 space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-mono bg-paper px-1.5 py-0.5 rounded">{o.indicator.type}</span>
                  <StatusBadge value={o.indicator.intel_status} />
                </div>
                <p><Mono>{o.indicator.normalised_value}</Mono></p>
                <p className="text-xs text-muted">Raw: <Mono className="text-[11px]">{o.raw_value}</Mono> · {o.method} · {Math.round(o.confidence * 100)}%</p>
              </li>
            ))}
          </ul>
        </Panel>
      </div>
    </div>
  );
}
