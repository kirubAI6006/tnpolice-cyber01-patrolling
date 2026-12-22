import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router";
import { useQuery } from "@tanstack/react-query";
import {
  LayoutDashboard, Upload, FileText, Fingerprint, Globe, Camera, CreditCard, Gauge, UserCheck,
  FileSignature, BellRing, FileDown, ScrollText, Settings, HelpCircle, Menu, X, LogOut, ShieldCheck, MoreHorizontal,
} from "lucide-react";
import { useAuth } from "@/features/auth/AuthProvider";
import { api } from "@/services/api";
import type { Metrics } from "@/types";
import { cx } from "./ui";

interface NavItem {
  to: string;
  label: string;
  tag: string;
  badgeKey?: "pending_reviews" | "alerts_open";
  icon: typeof LayoutDashboard;
}

interface NavGroup {
  title: string;
  tag: string;
  tagTone: string;
  items: NavItem[];
}

export const NAV_GROUPS: NavGroup[] = [
  {
    title: "Intake & Triage",
    tag: "INTAKE",
    tagTone: "bg-white/15 text-white",
    items: [
      { to: "/", label: "Overview", tag: "LIVE", icon: LayoutDashboard },
      { to: "/imports", label: "NCRP Imports", tag: "FILE", icon: Upload },
      { to: "/complaints", label: "Complaints", tag: "CASE", icon: FileText },
      { to: "/indicators", label: "Indicators", tag: "IOC", icon: Fingerprint },
    ],
  },
  {
    title: "Enrichment & Risk",
    tag: "INTEL",
    tagTone: "bg-info/30 text-[#bfdbfe]",
    items: [
      { to: "/domains", label: "Domains & Intel", tag: "DNS", icon: Globe },
      { to: "/evidence", label: "Website Evidence", tag: "SNAP", icon: Camera },
      { to: "/payment", label: "Payment Intel", tag: "PAY", icon: CreditCard },
      { to: "/risk", label: "Risk Assessments", tag: "RISK", icon: Gauge },
    ],
  },
  {
    title: "Review & Action",
    tag: "HITL",
    tagTone: "bg-signal/25 text-signal",
    items: [
      { to: "/verification", label: "Human Verification", tag: "GATE", badgeKey: "pending_reviews", icon: UserCheck },
      { to: "/notices", label: "Draft Notices", tag: "DRAFT", icon: FileSignature },
      { to: "/monitoring", label: "Monitoring & Alerts", tag: "WATCH", badgeKey: "alerts_open", icon: BellRing },
      { to: "/reports", label: "Reports & Exports", tag: "XLSX", icon: FileDown },
    ],
  },
  {
    title: "Governance",
    tag: "GOV",
    tagTone: "bg-ok/30 text-[#a7f3d0]",
    items: [
      { to: "/audit", label: "Audit Trail", tag: "HASH", icon: ScrollText },
      { to: "/admin", label: "Administration", tag: "ADMIN", icon: Settings },
      { to: "/about", label: "About / Help", tag: "INFO", icon: HelpCircle },
    ],
  },
];
export const NAV = NAV_GROUPS.flatMap((g) => g.items);
const TABS = ["/", "/imports", "/indicators", "/verification"];

function NavList({ counts, onNavigate }: { counts?: Partial<Record<"pending_reviews" | "alerts_open", number>>; onNavigate?: () => void }) {
  return (
    <div className="space-y-4">
      {NAV_GROUPS.map((g) => (
        <div key={g.title}>
          <div className="flex items-center justify-between gap-2 px-3 mb-1.5">
            <p className="text-xs font-semibold uppercase tracking-wider text-white/80">{g.title}</p>
            <span className={cx("rounded px-1.5 py-0.5 text-[10px] font-mono font-semibold tracking-wide", g.tagTone)}>{g.tag}</span>
          </div>
          <ul className="space-y-0.5">
            {g.items.map(({ to, label, tag, badgeKey, icon: Icon }) => {
              const liveCount = badgeKey ? (counts?.[badgeKey] ?? 0) : 0;
              return (
                <li key={to}>
                  <NavLink
                    to={to}
                    end={to === "/"}
                    onClick={onNavigate}
                    className={({ isActive }) => cx(
                      "flex items-center justify-between gap-2 rounded-md px-3 min-h-11 lg:min-h-9 text-sm transition-colors duration-150",
                      isActive ? "bg-signal text-signal-ink font-medium" : "text-white/80 hover:bg-white/10 hover:text-white",
                    )}
                  >
                    {({ isActive }) => (
                      <>
                        <span className="flex items-center gap-2.5 min-w-0">
                          <Icon size={16} aria-hidden="true" className="shrink-0" />
                          <span className="truncate">{label}</span>
                        </span>
                        {liveCount > 0 ? (
                          <span className={cx(
                            "shrink-0 rounded-full px-1.5 py-0.5 text-xs font-mono font-semibold num",
                            isActive ? "bg-ink text-signal" : "bg-risk text-white",
                          )}>
                            {liveCount}
                          </span>
                        ) : (
                          <span className={cx(
                            "shrink-0 rounded px-1.5 py-0.5 text-[10px] font-mono font-medium",
                            isActive ? "bg-ink/15 text-signal-ink" : "bg-white/10 text-white/75",
                          )}>
                            {tag}
                          </span>
                        )}
                      </>
                    )}
                  </NavLink>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
    </div>
  );
}

function Brand() {
  return (
    <div className="flex items-center gap-2.5 px-2">
      <span className="grid size-8 place-items-center rounded-md bg-signal text-signal-ink shrink-0"><ShieldCheck size={18} aria-hidden="true" /></span>
      <div className="leading-tight min-w-0">
        <p className="text-sm font-semibold text-white">CPDI</p>
        <p className="text-xs text-white/75 truncate">Cyber Patrolling Intelligence</p>
      </div>
    </div>
  );
}

export default function AppShell({ isDemo }: { isDemo: boolean }) {
  const { user, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const loc = useLocation();
  const activeNav = NAV.find((n) => (n.to === "/" ? loc.pathname === "/" : loc.pathname.startsWith(n.to)));
  const activeGroup = NAV_GROUPS.find((g) => g.items.some((i) => i.to === activeNav?.to));
  const { data: metrics } = useQuery({ queryKey: ["metrics"], queryFn: () => api<Metrics>("/dashboard/metrics"), staleTime: 30_000 });
  const counts = metrics ? { pending_reviews: metrics.pending_reviews, alerts_open: metrics.alerts_open } : undefined;

  useEffect(() => setOpen(false), [loc.pathname]);
  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  const userBlock = (
    <div className="border-t border-white/10 pt-3 mt-3 px-2">
      <p className="text-sm text-white truncate">{user?.full_name}</p>
      <p className="text-xs text-white/75 truncate">{user?.role_codes.join(" · ")}</p>
      <button onClick={() => void logout()} className="cursor-pointer mt-2 inline-flex items-center gap-2 text-sm text-white/85 hover:text-white min-h-11 lg:min-h-8">
        <LogOut size={15} aria-hidden="true" /> Sign out
      </button>
    </div>
  );

  return (
    <div className="min-h-[100dvh] lg:pl-72 bg-paper">
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 bg-signal px-3 py-2 rounded">Skip to content</a>

      {/* desktop sidebar */}
      <aside className="hidden lg:flex fixed inset-y-0 left-0 w-72 flex-col bg-ink p-3" aria-label="Main navigation">
        <div className="py-3"><Brand /></div>
        <nav className="flex-1 overflow-y-auto mt-2 pr-1"><NavList counts={counts} /></nav>
        {userBlock}
      </aside>

      {/* mobile app top bar */}
      <header className="lg:hidden sticky top-0 z-30 flex items-center justify-between gap-2 bg-ink px-3 h-14 shadow-sm">
        <div className="flex items-center gap-2.5 min-w-0">
          <span className="grid size-8 place-items-center rounded-md bg-signal text-signal-ink shrink-0"><ShieldCheck size={17} aria-hidden="true" /></span>
          <div className="min-w-0 leading-tight">
            <div className="flex items-center gap-1.5">
              <p className="text-sm font-semibold text-white truncate">{activeNav?.label ?? "CPDI"}</p>
              {activeGroup && <span className={cx("rounded px-1.5 py-0.5 text-[10px] font-mono font-semibold shrink-0", activeGroup.tagTone)}>{activeGroup.tag}</span>}
            </div>
            <p className="text-xs text-white/75 truncate">{user?.role_codes.join(" · ")}</p>
          </div>
        </div>
        <button onClick={() => setOpen(true)} aria-label="Open menu" aria-expanded={open} className="cursor-pointer grid size-11 place-items-center text-white rounded-md active:bg-white/10">
          <Menu size={22} />
        </button>
      </header>

      {/* mobile slide-in drawer */}
      {open && (
        <div className="lg:hidden fixed inset-0 z-40" role="dialog" aria-modal="true" aria-label="Menu">
          <div className="absolute inset-0 bg-black/55" onClick={() => setOpen(false)} />
          <div className="absolute inset-y-0 right-0 w-[min(320px,86vw)] bg-ink p-3 flex flex-col pb-safe">
            <div className="flex items-center justify-between py-2">
              <Brand />
              <button onClick={() => setOpen(false)} aria-label="Close menu" className="cursor-pointer grid size-11 place-items-center text-white"><X size={22} /></button>
            </div>
            <nav className="flex-1 overflow-y-auto mt-2"><NavList counts={counts} onNavigate={() => setOpen(false)} /></nav>
            {userBlock}
          </div>
        </div>
      )}

      {isDemo && (
        <div className="bg-signal text-signal-ink text-xs font-semibold px-4 py-1.5 flex items-center gap-2" role="note">
          <span className="rounded-sm bg-ink text-signal px-1.5 py-0.5 tracking-wide shrink-0">DEMO DATA</span>
          <span className="truncate">Synthetic records only · Not real complaints</span>
        </div>
      )}

      <main id="main" className="px-4 sm:px-6 lg:px-8 py-5 sm:py-6 pb-24 lg:pb-10 max-w-[1400px]">
        <Outlet />
        <p className="mt-12 border-t border-line pt-4 text-xs text-muted max-w-3xl">
          The application provides intelligence support only. It does not determine guilt, establish ownership, or replace investigation, legal review, or authorised human decision-making.
        </p>
      </main>

      {/* mobile bottom tab bar */}
      <nav className="lg:hidden fixed bottom-0 inset-x-0 z-30 border-t border-line bg-surface/95 backdrop-blur pb-safe" aria-label="Quick navigation">
        <ul className="grid grid-cols-5">
          {NAV.filter((n) => TABS.includes(n.to)).map(({ to, label, icon: Icon }) => (
            <li key={to}>
              <NavLink to={to} end={to === "/"} className={({ isActive }) => cx("flex flex-col items-center justify-center gap-0.5 h-14 text-xs", isActive ? "text-ink font-semibold" : "text-muted")}>
                {({ isActive }) => (<>
                  <span className={cx("grid place-items-center rounded-full w-10 h-6 transition-colors duration-150", isActive && "bg-signal text-signal-ink")}><Icon size={18} aria-hidden="true" /></span>
                  {label.split(" ").at(-1)}
                </>)}
              </NavLink>
            </li>
          ))}
          <li>
            <button onClick={() => setOpen(true)} className="cursor-pointer w-full flex flex-col items-center justify-center gap-0.5 h-14 text-xs text-muted">
              <span className="grid place-items-center w-10 h-6"><MoreHorizontal size={18} aria-hidden="true" /></span>More
            </button>
          </li>
        </ul>
      </nav>
    </div>
  );
}
