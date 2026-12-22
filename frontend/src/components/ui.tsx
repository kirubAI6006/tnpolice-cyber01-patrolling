import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from "react";
import { useId } from "react";
import { AlertTriangle, CheckCircle2, CircleDot, Info, ShieldAlert, Loader2, Inbox } from "lucide-react";

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");
export { cx };

type BtnVariant = "primary" | "secondary" | "danger" | "ghost";
export function Button({ variant = "primary", className, ...p }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: BtnVariant }) {
  const v = {
    primary: "bg-signal text-signal-ink hover:bg-signal-hover border-signal",
    secondary: "bg-surface text-ink border-line-2 hover:bg-paper",
    danger: "bg-risk text-white border-risk hover:bg-risk-hover",
    ghost: "bg-transparent border-transparent text-ink-2 hover:bg-black/5",
  }[variant];
  return (
    <button
      {...p}
      className={cx("cursor-pointer inline-flex items-center justify-center gap-2 rounded-md border px-4 min-h-11 lg:min-h-9 text-sm font-medium transition-colors duration-150 disabled:opacity-50 disabled:cursor-not-allowed active:opacity-85", v, className)}
    />
  );
}

export function Field({ label, hint, ...p }: InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string }) {
  const id = useId();
  return (
    <div className="space-y-1.5">
      <label htmlFor={id} className="block text-sm font-medium text-ink-2">{label}</label>
      <input id={id} {...p} className={cx("w-full rounded-md border border-line-2 bg-surface px-3 min-h-11 lg:min-h-9 text-sm placeholder:text-muted", p.className)} />
      {hint && <p className="text-xs text-muted">{hint}</p>}
    </div>
  );
}

export function Select({ label, children, ...p }: SelectHTMLAttributes<HTMLSelectElement> & { label: string }) {
  const id = useId();
  return (
    <div className="space-y-1.5 min-w-0">
      <label htmlFor={id} className="block text-xs font-medium text-muted">{label}</label>
      <select id={id} {...p} className="w-full rounded-md border border-line-2 bg-surface px-2.5 min-h-11 lg:min-h-9 text-sm">{children}</select>
    </div>
  );
}

export function Panel({ title, action, children, className }: { title?: ReactNode; action?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={cx("rounded-lg border border-line bg-surface", className)}>
      {title && (
        <header className="flex items-center justify-between gap-3 border-b border-line px-4 py-3">
          <h2 className="text-sm font-semibold">{title}</h2>
          {action}
        </header>
      )}
      <div className="p-4">{children}</div>
    </section>
  );
}

export function PageHeader({ title, description, actions }: { title: string; description?: string; actions?: ReactNode }) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between mb-6">
      <div className="min-w-0">
        <h1 className="text-xl sm:text-2xl font-semibold tracking-tight">{title}</h1>
        {description && <p className="mt-1 text-sm text-muted max-w-2xl">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </div>
  );
}

type Tone = "neutral" | "warn" | "risk" | "ok" | "info";
const TONE: Record<string, Tone> = {
  PREVIOUSLY_REPORTED: "warn", SUSPECTED: "warn", REPORTED: "warn", MEDIUM: "warn", REQUIRES_VERIFICATION: "warn",
  POSSIBLE: "warn", LOW_CONFIDENCE_REVIEW: "warn", PENDING_REVIEW: "warn", REQUIRES_FURTHER_EXAMINATION: "warn", DUPLICATE: "warn",
  BLACKLISTED_CONFIRMED: "risk", PREVIOUSLY_ACTIONED: "risk", HIGH: "risk", CRITICAL: "risk", OBSERVED: "risk", REJECTED: "risk", FAILED: "risk",
  WHITELISTED: "ok", LOW: "ok", CONFIRMED: "ok", BENIGN_FALSE_POSITIVE: "ok", ACCEPTED: "ok", DONE: "ok", REVIEWED: "ok",
  UNDER_MONITORING: "info", NOT_ASSESSED: "info", NOT_RUN_OFFLINE: "info", QUEUED: "info",
};
const TONE_CLS: Record<Tone, string> = {
  neutral: "bg-paper text-ink-2 border-line-2",
  warn: "bg-warn-soft text-warn border-warn/30",
  risk: "bg-risk-soft text-risk border-risk/30",
  ok: "bg-ok-soft text-ok border-ok/30",
  info: "bg-info-soft text-info border-info/30",
};
const TONE_ICON = { neutral: CircleDot, warn: AlertTriangle, risk: ShieldAlert, ok: CheckCircle2, info: Info };

export function StatusBadge({ value }: { value: string }) {
  const tone = TONE[value] ?? "neutral";
  const Icon = TONE_ICON[tone];
  return (
    <span className={cx("inline-flex items-center gap-1 whitespace-nowrap rounded border px-2 py-0.5 text-xs font-medium", TONE_CLS[tone])}>
      <Icon size={13} aria-hidden="true" />
      {value.replaceAll("_", " ").toLowerCase().replace(/^\w/, (c) => c.toUpperCase())}
    </span>
  );
}

export function Mono({ children, className }: { children: ReactNode; className?: string }) {
  return <span className={cx("font-mono text-[13px] break-all", className)}>{children}</span>;
}

export const Loading = () => (
  <div role="status" className="flex items-center gap-2 py-10 justify-center text-sm text-muted"><Loader2 className="animate-spin" size={16} /> Loading…</div>
);
export const ErrorState = ({ error }: { error: unknown }) => (
  <div role="alert" className="rounded-md border border-risk/30 bg-risk-soft p-4 text-sm text-risk">{error instanceof Error ? error.message : "Something went wrong"}</div>
);
export const EmptyState = ({ title, body }: { title: string; body?: string }) => (
  <div className="flex flex-col items-center text-center py-12 px-4">
    <Inbox className="text-muted" size={28} aria-hidden="true" />
    <p className="mt-3 font-medium">{title}</p>
    {body && <p className="mt-1 text-sm text-muted max-w-sm">{body}</p>}
  </div>
);

export interface SummaryBox {
  label: string;
  value: number | string;
  sub?: string;
  tone?: "default" | "risk" | "warn" | "ok" | "info";
}

export function SummaryStrip({ items }: { items: SummaryBox[] }) {
  const border = {
    default: "border-l-ink",
    risk: "border-l-risk",
    warn: "border-l-warn",
    ok: "border-l-ok",
    info: "border-l-info",
  };
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-5" role="region" aria-label="Category summary">
      {items.map((it) => (
        <div key={it.label} className={cx("rounded-lg border border-line border-l-4 bg-surface p-3.5", border[it.tone ?? "default"])}>
          <p className="text-xs font-medium text-muted truncate">{it.label}</p>
          <p className="mt-1 text-2xl font-semibold tracking-tight num">{it.value}</p>
          {it.sub && <p className="mt-0.5 text-xs text-muted truncate">{it.sub}</p>}
        </div>
      ))}
    </div>
  );
}
