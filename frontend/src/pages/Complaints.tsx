import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router";
import { api } from "@/services/api";
import type { Complaint, Page } from "@/types";
import { EmptyState, ErrorState, Field, Loading, Mono, PageHeader, SummaryStrip } from "@/components/ui";
import { DataTable, Pager } from "@/components/DataTable";

export default function Complaints() {
  const nav = useNavigate();
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const { data, isLoading, error } = useQuery({
    queryKey: ["complaints", page, q],
    queryFn: () => api<Page<Complaint>>(`/complaints?page=${page}&page_size=20${q ? `&q=${encodeURIComponent(q)}` : ""}`),
  });

  return (
    <div>
      <PageHeader title="Complaints" description="Normalised complaint records linked to source rows and extracted indicators." />
      {data && (
        <SummaryStrip items={[
          { label: "Total complaints", value: data.total },
          { label: "Shown on page", value: data.items.length, tone: "info" },
          { label: "Districts (page)", value: new Set(data.items.map((c) => c.district).filter(Boolean)).size },
          { label: "Categories (page)", value: new Set(data.items.map((c) => c.category).filter(Boolean)).size },
        ]} />
      )}
      <div className="mb-4 max-w-md">
        <Field label="Search acknowledgement no. or narrative" value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} placeholder="e.g. SYN-2026 or UPI…" />
      </div>
      {isLoading ? <Loading /> : error ? <ErrorState error={error} /> : !data?.items.length ? (
        <EmptyState title="No complaints found" />
      ) : (
        <>
          <DataTable
            caption="Complaints"
            rows={data.items}
            rowKey={(c) => c.id}
            onRow={(c) => nav(`/complaints/${c.id}`)}
            cols={[
              { key: "ack", header: "Ack No.", primary: true, cell: (c) => <Mono>{c.ncrp_ack_no || c.id.slice(0, 8)}</Mono> },
              { key: "date", header: "Date", className: "num", cell: (c) => c.complaint_date || "—" },
              { key: "dist", header: "District", cell: (c) => c.district || "—" },
              { key: "cat", header: "Category", cell: (c) => c.category || "—" },
              { key: "narr", header: "Narrative excerpt", cell: (c) => <p className="line-clamp-2 text-xs text-ink-2 max-w-md">{c.narrative}</p> },
            ]}
          />
          <Pager page={data.page} total={data.total} size={data.page_size} onPage={setPage} />
        </>
      )}
    </div>
  );
}
