import React, { createContext, useContext, useEffect, useState } from "react";
import { authApi } from "../api/endpoints";
import type { User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string, mfaCode?: string) => Promise<{ mfaRequired?: boolean; otpPreview?: string }>;
  register: (payload: {
    email: string;
    username: string;
    password: string;
    first_name: string;
    last_name: string;
  }) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = async () => {
    const token = localStorage.getItem("fx_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await authApi.me();
      setUser(res.data);
    } catch {
      localStorage.removeItem("fx_access_token");
      localStorage.removeItem("fx_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshUser();
  }, []);

  const login = async (email: string, password: string, mfa_code?: string) => {
    const res = await authApi.login({ email, password, mfa_code });
    if (res.data.mfa_required) {
      return { mfaRequired: true, otpPreview: res.data.simulated_otp_preview };
    }
    if (res.data.tokens && res.data.user) {
      localStorage.setItem("fx_access_token", res.data.tokens.access);
      localStorage.setItem("fx_refresh_token", res.data.tokens.refresh);
      setUser(res.data.user);
    }
    return {};
  };

  const register = async (payload: {
    email: string;
    username: string;
    password: string;
    first_name: string;
    last_name: string;
  }) => {
    const res = await authApi.register(payload);
    localStorage.setItem("fx_access_token", res.data.tokens.access);
    localStorage.setItem("fx_refresh_token", res.data.tokens.refresh);
    setUser(res.data.user);
  };

  const logout = async () => {
    const refresh = localStorage.getItem("fx_refresh_token");
    try {
      await authApi.logout(refresh);
    } catch {
      // Ignore network errors on logout
    }
    localStorage.removeItem("fx_access_token");
    localStorage.removeItem("fx_refresh_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
