import { lazy, Suspense, type ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { QueryClient, QueryClientProvider, useQuery } from "@tanstack/react-query";
import { AuthProvider, useAuth } from "@/features/auth/AuthProvider";
import LoginPage from "@/features/auth/LoginPage";
import AppShell from "@/components/AppShell";
import { Loading } from "@/components/ui";
import { api } from "@/services/api";
import { About, Admin, Domains, Evidence, Reports } from "@/pages/Secondary";
import { Monitoring, Notices, Payment } from "@/pages/OpsScreens";

const Dashboard = lazy(() => import("@/pages/Dashboard"));
const Imports = lazy(() => import("@/pages/Imports"));
const Complaints = lazy(() => import("@/pages/Complaints"));
const ComplaintDetail = lazy(() => import("@/pages/ComplaintDetail"));
const Indicators = lazy(() => import("@/pages/Indicators"));
const Risk = lazy(() => import("@/pages/Risk"));
const Verification = lazy(() => import("@/pages/Verification"));
const Audit = lazy(() => import("@/pages/Audit"));

const qc = new QueryClient({ defaultOptions: { queries: { staleTime: 15_000, retry: 1 } } });

function Guard({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <Loading />;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function ShellWithEnv() {
  const { data } = useQuery({ queryKey: ["health"], queryFn: () => api<{ env: string }>("/health") });
  return <AppShell isDemo={(data?.env ?? "demo") === "demo"} />;
}

export default function App() {
  return (
    <QueryClientProvider client={qc}>
      <AuthProvider>
        <BrowserRouter basename={import.meta.env.BASE_URL}>
          <Suspense fallback={<Loading />}>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/public" element={<div className="max-w-3xl mx-auto p-6"><About /></div>} />
              <Route element={<Guard><ShellWithEnv /></Guard>}>
                <Route index element={<Dashboard />} />
                <Route path="imports" element={<Imports />} />
                <Route path="complaints" element={<Complaints />} />
                <Route path="complaints/:id" element={<ComplaintDetail />} />
                <Route path="indicators" element={<Indicators />} />
                <Route path="domains" element={<Domains />} />
                <Route path="evidence" element={<Evidence />} />
                <Route path="payment" element={<Payment />} />
                <Route path="risk" element={<Risk />} />
                <Route path="verification" element={<Verification />} />
                <Route path="notices" element={<Notices />} />
                <Route path="monitoring" element={<Monitoring />} />
                <Route path="reports" element={<Reports />} />
                <Route path="audit" element={<Audit />} />
                <Route path="admin" element={<Admin />} />
                <Route path="about" element={<About />} />
              </Route>
            </Routes>
          </Suspense>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}
