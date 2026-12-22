import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router";
import { ShieldCheck } from "lucide-react";
import { post, ApiError } from "@/services/api";
import { useAuth } from "@/features/auth/AuthProvider";
import { Button, Field } from "@/components/ui";

export default function LoginPage() {
  const nav = useNavigate();
  const { refreshUser } = useAuth();
  const [email, setEmail] = useState("officer@demo.local");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setErr("");
    try {
      await post<{ access_token: string }>("/auth/login", { email, password });
      await refreshUser();
      nav("/", { replace: true });
    } catch (x) {
      setErr(x instanceof ApiError ? x.message : "Sign-in failed");
    } finally { setBusy(false); }
  }

  return (
    <div className="min-h-[100dvh] grid lg:grid-cols-[1fr_480px]">
      <section className="hidden lg:flex flex-col justify-between bg-ink text-white p-12">
        <div className="flex items-center gap-3">
          <span className="grid size-10 place-items-center rounded-md bg-signal text-signal-ink"><ShieldCheck size={22} /></span>
          <span className="font-semibold tracking-tight">CPDI</span>
        </div>
        <div className="max-w-lg">
          <h1 className="text-4xl font-semibold leading-tight">Cyber patrolling, with every finding traceable to its source.</h1>
          <p className="mt-4 text-white/70 leading-relaxed">Import NCRP complaints, extract digital indicators, correlate with local intelligence, and route every recommendation through human verification.</p>
        </div>
        <p className="text-sm text-white/60 max-w-md">Intelligence support only. Does not determine guilt, establish ownership, or replace investigation or authorised decision-making.</p>
      </section>

      <main className="flex items-center justify-center p-6 sm:p-10">
        <form onSubmit={submit} className="w-full max-w-sm space-y-5" aria-describedby="login-err">
          <div className="lg:hidden flex items-center gap-2 mb-6">
            <span className="grid size-9 place-items-center rounded-md bg-signal text-signal-ink"><ShieldCheck size={20} /></span>
            <span className="font-semibold">CPDI</span>
          </div>
          <div>
            <h2 className="text-2xl font-semibold">Sign in</h2>
            <p className="text-sm text-muted mt-1">Authorised personnel only. All access is audited.</p>
          </div>
          <Field label="Email" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <Field label="Password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          {err && <p id="login-err" role="alert" className="text-sm text-risk">{err}</p>}
          <Button type="submit" className="w-full" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</Button>
          <div className="rounded-md border border-line bg-surface p-3 text-xs text-muted">
            <p className="font-medium text-ink-2">Demo environment</p>
            <p className="mt-1">Synthetic users: officer@, analyst@, supervisor@, admin@demo.local. Password from <code className="font-mono">DEMO_PASSWORD</code>.</p>
          </div>
        </form>
      </main>
    </div>
  );
}
