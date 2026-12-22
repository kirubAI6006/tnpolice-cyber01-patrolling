import { createContext, useContext, type ReactNode } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { api, post } from "@/services/api";
import type { Role, User } from "@/types";

interface Ctx {
  user: User | null;
  loading: boolean;
  refreshUser: () => Promise<void>;
  logout: () => Promise<void>;
  can: (...r: Role[]) => boolean;
}
const AuthCtx = createContext<Ctx>(null!);

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient();
  const { data, isLoading } = useQuery({
    queryKey: ["me"],
    queryFn: () => api<User>("/auth/me"),
    retry: false,
  });

  const user = data ?? null;
  const refreshUser = async () => {
    await qc.fetchQuery({ queryKey: ["me"], queryFn: () => api<User>("/auth/me") });
  };
  const logout = async () => {
    await post("/auth/logout", {}).catch(() => null);
    qc.clear();
    window.location.assign("/login");
  };
  const can = (...r: Role[]) => !!user?.role_codes.some((c) => r.includes(c));

  return <AuthCtx.Provider value={{ user, loading: isLoading, refreshUser, logout, can }}>{children}</AuthCtx.Provider>;
}

export const useAuth = () => useContext(AuthCtx);
