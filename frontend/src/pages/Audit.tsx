import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { api } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import type { AuditEvent, Page } from "@/types";
import { Button, ErrorState, Loading, Mono, PageHeader, Panel, SummaryStrip } from "@/components/ui";
import { DataTable, Pager } from "@/components/DataTable";

export default function Audit() {
  const { can } = useAuth();
  const [page, setPage] = useState(1);
  const list = useQuery({ queryKey: ["audit", page], queryFn: () => api<Page<AuditEvent>>(`/audit?page=${page}&page_size=30`), enabled: can("SUPERVISOR", "ADMIN") });
  const verify = useMutation({ mutationFn: () => api<{ valid: boolean; checked: number; broken_at_seq: number | null }>("/audit/verify") });

  if (!can("SUPERVISOR", "ADMIN")) {
    return <div><PageHeader title="Audit Trail" /><Panel><p className="text-sm text-muted">Requires SUPERVISOR or ADMIN role.</p></Panel></div>;
  }

  return (
    <div>
      <PageHeader
        title="Audit Trail"
        description="Append-only, SHA-256 hash-chained operational events."
        actions={<Button onClick={() => verify.mutate()} disabled={verify.isPending}><ShieldCheck size={16} /> Verify hash chain</Button>}
      />
      {list.data && (
        <SummaryStrip items={[
          { label: "Total audit events", value: list.data.total },
          { label: "Unique action types", value: new Set(list.data.items.map((e) => e.action)).size, tone: "info" },
          { label: "Active actors (page)", value: new Set(list.data.items.map((e) => e.actor_email).filter(Boolean)).size },
          { label: "Chain status", value: verify.data ? (verify.data.valid ? "Intact" : "Broken") : "Unchecked", tone: verify.data ? (verify.data.valid ? "ok" : "risk") : "default" },
        ]} />
      )}
      {verify.data && (
        <div role="status" className={`mb-4 rounded-md border p-3 text-sm ${verify.data.valid ? "border-ok/30 bg-ok-soft text-ok" : "border-risk/30 bg-risk-soft text-risk"}`}>
          {verify.data.valid ? `Hash chain intact (${verify.data.checked} events verified).` : `Chain broken at sequence #${verify.data.broken_at_seq}!`}
        </div>
      )}
      {list.isLoading ? <Loading /> : list.error ? <ErrorState error={list.error} /> : list.data && (
        <>
          <DataTable
            caption="Audit events"
            rows={list.data.items}
            rowKey={(e) => String(e.seq)}
            cols={[
              { key: "seq", header: "#", primary: true, className: "num", cell: (e) => `#${e.seq} · ${e.action}` },
              { key: "actor", header: "Actor", cell: (e) => e.actor_email ?? "system" },
              { key: "ent", header: "Entity", cell: (e) => e.entity_type ? `${e.entity_type}:${(e.entity_id ?? "").slice(0, 8)}` : "—" },
              { key: "at", header: "Time", className: "num text-xs text-muted", cell: (e) => new Date(e.at).toLocaleString() },
              { key: "hash", header: "SHA-256", cell: (e) => <Mono className="text-[11px] text-muted">{e.hash.slice(0, 14)}…</Mono> },
            ]}
          />
          <Pager page={list.data.page} total={list.data.total} size={list.data.page_size} onPage={setPage} />
        </>
      )}
    </div>
  );
}
