import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Upload } from "lucide-react";
import { api, post } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { Batch, Page, SourceRow } from "@/types";
import { Button, EmptyState, ErrorState, Loading, Mono, PageHeader, Panel, StatusBadge, SummaryStrip } from "@/components/ui";
import { DataTable } from "@/components/DataTable";

export default function Imports() {
  const { can } = useAuth();
  const qc = useQueryClient();
  const [file, setFile] = useState<File | null>(null);
  const [narrCol, setNarrCol] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const list = useQuery({ queryKey: ["imports"], queryFn: () => api<Page<Batch>>("/imports?page_size=50") });
  const detail = useQuery({
    queryKey: ["import", selectedId],
    queryFn: () => api<{ batch: Batch; issues: SourceRow[] }>(`/imports/${selectedId}`),
    enabled: !!selectedId,
  });

  const up = useMutation({
    mutationFn: (f: File) => {
      const fd = new FormData();
      fd.append("file", f);
      if (narrCol.trim()) fd.append("mapping", JSON.stringify({ narrative: narrCol.trim() }));
      return post<{ batch_id: string; rows_read: number; accepted: number; duplicate: number; rejected: number; indicators: number; warnings: string[] }>("/imports", fd);
    },
    onSuccess: (res) => {
      setFile(null);
      setSelectedId(res.batch_id);
      qc.invalidateQueries({ queryKey: ["imports"] });
      qc.invalidateQueries({ queryKey: ["metrics"] });
    },
  });

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (file) up.mutate(file);
  }

  return (
    <div>
      <PageHeader title="NCRP Imports" description="Upload CSV or XLSX complaint exports. Originals hashed (SHA-256) and stored read-only; duplicates and rejected rows preserved with reasons." />

      {list.data && (
        <SummaryStrip items={[
          { label: "Total batches", value: list.data.total },
          { label: "Rows accepted", value: list.data.items.reduce((s, b) => s + b.rows_accepted, 0), tone: "ok" },
          { label: "Duplicates flagged", value: list.data.items.reduce((s, b) => s + b.rows_duplicate, 0), tone: "warn" },
          { label: "Rows rejected", value: list.data.items.reduce((s, b) => s + b.rows_rejected, 0), tone: "risk" },
        ]} />
      )}

      {can("OFFICER", "ADMIN") && (
        <Panel title="Upload NCRP export" className="mb-6">
          <form onSubmit={onSubmit} className="flex flex-col sm:flex-row sm:items-end gap-3">
            <div className="flex-1 min-w-0">
              <label htmlFor="ncrp-file" className="block text-sm font-medium text-ink-2 mb-1.5">Spreadsheet file (.csv or .xlsx, no macros)</label>
              <input id="ncrp-file" type="file" accept=".csv,.xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                className="block w-full text-sm file:mr-3 file:rounded-md file:border file:border-line-2 file:bg-paper file:px-3 file:py-2 file:text-sm file:font-medium" />
            </div>
            <div className="sm:w-56">
              <label htmlFor="narr-col" className="block text-xs font-medium text-muted mb-1">Narrative column override (optional)</label>
              <input id="narr-col" value={narrCol} onChange={(e) => setNarrCol(e.target.value)} placeholder="Auto-detect"
                className="w-full rounded-md border border-line-2 bg-surface px-2.5 min-h-11 lg:min-h-9 text-sm" />
            </div>
            <Button type="submit" disabled={!file || up.isPending}><Upload size={16} /> {up.isPending ? "Importing…" : "Import batch"}</Button>
          </form>
          {up.error && <div className="mt-3"><ErrorState error={up.error} /></div>}
          {up.data && (
            <div className="mt-4 rounded-md border border-ok/30 bg-ok-soft p-3 text-sm">
              <p className="font-medium text-ok">Import complete: {up.data.accepted} accepted, {up.data.duplicate} duplicate, {up.data.rejected} rejected ({up.data.indicators} indicator hits).</p>
              {up.data.warnings.map((w, i) => <p key={i} className="mt-1 text-xs text-warn">{w}</p>)}
            </div>
          )}
        </Panel>
      )}

      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : !list.data?.items.length ? (
        <EmptyState title="No import batches yet" body="Upload a synthetic NCRP CSV or XLSX file to begin." />
      ) : (
        <DataTable
          caption="Import batches"
          rows={list.data.items}
          rowKey={(b) => b.id}
          onRow={(b) => setSelectedId(b.id)}
          cols={[
            { key: "file", header: "File", primary: true, cell: (b) => <div><p className="font-medium">{b.filename}</p><Mono className="text-[11px] text-muted">{b.sha256.slice(0, 16)}…</Mono></div> },
            { key: "read", header: "Read", className: "num", cell: (b) => b.rows_read },
            { key: "acc", header: "Accepted", className: "num text-ok font-medium", cell: (b) => b.rows_accepted },
            { key: "dup", header: "Duplicate", className: "num text-warn", cell: (b) => b.rows_duplicate },
            { key: "rej", header: "Rejected", className: "num text-risk", cell: (b) => b.rows_rejected },
            { key: "at", header: "Uploaded", cell: (b) => <span className="text-xs text-muted num">{new Date(b.created_at).toLocaleString()}</span> },
          ]}
        />
      )}

      {selectedId && detail.data && (
        <Panel title={`Batch details · ${detail.data.batch.filename}`} className="mt-6" action={<Button variant="ghost" onClick={() => setSelectedId(null)}>Close</Button>}>
          <div className="grid sm:grid-cols-2 gap-4 text-xs mb-4">
            <div><span className="text-muted">SHA-256: </span><Mono>{detail.data.batch.sha256}</Mono></div>
            <div><span className="text-muted">Column mapping: </span><Mono>{JSON.stringify(detail.data.batch.column_mapping)}</Mono></div>
          </div>
          {detail.data.issues.length === 0 ? <p className="text-sm text-muted">No duplicate or rejected rows in this batch.</p> : (
            <DataTable
              caption="Duplicate and rejected rows"
              rows={detail.data.issues}
              rowKey={(r) => String(r.row_number)}
              cols={[
                { key: "row", header: "Row #", primary: true, className: "num", cell: (r) => `Row ${r.row_number}` },
                { key: "status", header: "Status", cell: (r) => <StatusBadge value={r.status} /> },
                { key: "reason", header: "Reason", cell: (r) => r.reason ?? "—" },
                { key: "raw", header: "Source row", cell: (r) => <Mono className="text-[11px] text-muted">{JSON.stringify(r.raw).slice(0, 140)}</Mono> },
              ]}
            />
          )}
        </Panel>
      )}
    </div>
  );
}
