import type { ReactNode } from "react";
import { cx } from "./ui";

export interface Col<T> { key: string; header: string; cell: (row: T) => ReactNode; className?: string; primary?: boolean }

/** Table on md+, stacked cards on mobile. */
export function DataTable<T>({ rows, cols, rowKey, onRow, caption }: {
  rows: T[]; cols: Col<T>[]; rowKey: (r: T) => string; onRow?: (r: T) => void; caption: string;
}) {
  return (
    <>
      <div className="hidden md:block overflow-x-auto rounded-lg border border-line bg-surface">
        <table className="w-full text-sm">
          <caption className="sr-only">{caption}</caption>
          <thead className="bg-paper text-left text-xs text-muted">
            <tr>{cols.map((c) => <th key={c.key} scope="col" className={cx("px-4 py-2.5 font-medium", c.className)}>{c.header}</th>)}</tr>
          </thead>
          <tbody className="divide-y divide-line">
            {rows.map((r) => (
              <tr key={rowKey(r)} onClick={onRow && (() => onRow(r))} className={cx(onRow && "cursor-pointer hover:bg-paper")}>
                {cols.map((c) => <td key={c.key} className={cx("px-4 py-3 align-top", c.className)}>{c.cell(r)}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <ul className="md:hidden space-y-2" aria-label={caption}>
        {rows.map((r) => {
          const primary = cols.find((c) => c.primary) ?? cols[0];
          const inner = (
            <>
              <div className="font-medium min-w-0">{primary.cell(r)}</div>
              <dl className="mt-2 grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs">
                {cols.filter((c) => c !== primary).map((c) => (
                  <div key={c.key} className="min-w-0">
                    <dt className="text-muted">{c.header}</dt>
                    <dd className="mt-0.5 min-w-0">{c.cell(r)}</dd>
                  </div>
                ))}
              </dl>
            </>
          );
          return (
            <li key={rowKey(r)} className="rounded-lg border border-line bg-surface">
              {onRow ? <button type="button" onClick={() => onRow(r)} className="w-full text-left p-3.5">{inner}</button> : <div className="p-3.5">{inner}</div>}
            </li>
          );
        })}
      </ul>
    </>
  );
}

export function Pager({ page, total, size, onPage }: { page: number; total: number; size: number; onPage: (p: number) => void }) {
  const last = Math.max(1, Math.ceil(total / size));
  return (
    <nav className="mt-4 flex items-center justify-between text-sm text-muted" aria-label="Pagination">
      <span className="num">{total} records · page {page} of {last}</span>
      <div className="flex gap-2">
        <button className="min-h-11 lg:min-h-9 px-3 rounded-md border border-line-2 bg-surface disabled:opacity-40" disabled={page <= 1} onClick={() => onPage(page - 1)}>Previous</button>
        <button className="min-h-11 lg:min-h-9 px-3 rounded-md border border-line-2 bg-surface disabled:opacity-40" disabled={page >= last} onClick={() => onPage(page + 1)}>Next</button>
      </div>
    </nav>
  );
}
