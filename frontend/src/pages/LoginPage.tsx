import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ShieldCheck } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { extractErrorMessage } from "../api/client";

const DEMO_ACCOUNTS = [
  { label: "Customer", email: "customer@fintechx.demo" },
  { label: "Admin", email: "admin@fintechx.demo" },
  { label: "Employee", email: "employee@fintechx.demo" },
  { label: "Branch Mgr", email: "manager@fintechx.demo" },
  { label: "Risk Analyst", email: "analyst@fintechx.demo" },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("customer@fintechx.demo");
  const [password, setPassword] = useState("FinTechX@2026!");
  const [mfaCode, setMfaCode] = useState("");
  const [mfaPrompt, setMfaPrompt] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (!email.includes("@") || password.length < 6) {
      setError("Please enter a valid email and password.");
      return;
    }
    setSubmitting(true);
    try {
      const res = await login(email, password, mfaCode || undefined);
      if (res.mfaRequired) {
        setMfaPrompt(res.otpPreview || "Check OTP");
      } else {
        navigate("/");
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 px-4 py-12">
      <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-8 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-600 text-white">
            <ShieldCheck className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white">FinTechX Banking</h1>
            <p className="text-xs text-slate-400">Enterprise Intelligent Financial Platform</p>
          </div>
        </div>

        {error && (
          <div className="mb-4 rounded-lg border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="fx-input"
              required
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="fx-input"
              required
            />
          </div>

          {mfaPrompt && (
            <div>
              <label className="mb-1 block text-xs font-medium text-amber-300">
                Simulated MFA OTP (Preview: {mfaPrompt})
              </label>
              <input
                type="text"
                value={mfaCode}
                onChange={(e) => setMfaCode(e.target.value)}
                placeholder="Enter 6-digit OTP"
                className="fx-input"
                required
              />
            </div>
          )}

          <button type="submit" disabled={submitting} className="fx-btn-primary w-full">
            {submitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-6 border-t border-slate-800 pt-5">
          <p className="mb-2 text-xs font-medium text-slate-400">
            Quick Fill Simulated Role Accounts (Password: FinTechX@2026!):
          </p>
          <div className="flex flex-wrap gap-1.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => {
                  setEmail(acc.email);
                  setPassword("FinTechX@2026!");
                }}
                className="rounded-md border border-slate-700 bg-slate-800 px-2.5 py-1 text-xs text-slate-300 hover:border-blue-500 hover:text-white"
              >
                {acc.label}
              </button>
            ))}
          </div>
        </div>

        <p className="mt-6 text-center text-xs text-slate-400">
          New to FinTechX?{" "}
          <Link to="/register" className="font-semibold text-blue-400 hover:underline">
            Open a Customer Account
          </Link>
        </p>
      </div>
    </div>
  );
};
