import React, { useEffect, useState } from "react";
import { Shield, UserCheck } from "lucide-react";
import { authApi, customersApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import type { KYCDocument } from "../types";

export const ProfilePage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const { theme, setTheme } = useTheme();
  const [firstName, setFirstName] = useState(user?.first_name || "");
  const [lastName, setLastName] = useState(user?.last_name || "");
  const [phone, setPhone] = useState(user?.phone_number || "");
  const [mfaEnabled, setMfaEnabled] = useState(user?.mfa_enabled || false);

  const [currPw, setCurrPw] = useState("");
  const [newPw, setNewPw] = useState("");

  const [docType, setDocType] = useState("PASSPORT");
  const [docNum, setDocNum] = useState("");
  const [kycDocs, setKycDocs] = useState<KYCDocument[]>([]);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    customersApi.listKYC().then((res) => setKycDocs(res.data.results));
  }, []);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await authApi.updateMe({
        first_name: firstName,
        last_name: lastName,
        phone_number: phone,
        mfa_enabled: mfaEnabled,
        preferred_theme: theme,
      });
      await refreshUser();
      setMsg("Profile updated.");
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await authApi.changePassword({ current_password: currPw, new_password: newPw });
      setCurrPw("");
      setNewPw("");
      setMsg("Password changed successfully.");
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const submitKyc = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await customersApi.submitKYC({
        document_type: docType,
        document_number: docNum,
        issuing_country: "United States",
      });
      setDocNum("");
      const res = await customersApi.listKYC();
      setKycDocs(res.data.results);
      setMsg("KYC document submitted for review.");
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Profile, Security & KYC</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Manage your identity details, simulated MFA protection, theme, and KYC submissions.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={saveProfile} className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Profile & Preferences</h2>
          <div className="grid grid-cols-2 gap-3">
            <input type="text" value={firstName} onChange={(e) => setFirstName(e.target.value)} className="fx-input" placeholder="First Name" />
            <input type="text" value={lastName} onChange={(e) => setLastName(e.target.value)} className="fx-input" placeholder="Last Name" />
          </div>
          <input type="text" value={phone} onChange={(e) => setPhone(e.target.value)} className="fx-input" placeholder="Phone Number" />
          <div className="flex items-center justify-between text-sm">
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={mfaEnabled} onChange={(e) => setMfaEnabled(e.target.checked)} />
              Enable Simulated Login MFA
            </label>
            <select
              value={theme}
              onChange={(e) => setTheme(e.target.value as "dark" | "light")}
              className="fx-input w-32"
            >
              <option value="dark">Dark Theme</option>
              <option value="light">Light Theme</option>
            </select>
          </div>
          <button type="submit" className="fx-btn-primary">Save Preferences</button>
        </form>

        <form onSubmit={changePassword} className="fx-card space-y-3">
          <h2 className="flex items-center gap-2 text-base font-semibold">
            <Shield className="h-4 w-4 text-blue-500" /> Change Password
          </h2>
          <input type="password" value={currPw} onChange={(e) => setCurrPw(e.target.value)} placeholder="Current Password" className="fx-input" required />
          <input type="password" value={newPw} onChange={(e) => setNewPw(e.target.value)} placeholder="New Password (min 8 chars)" className="fx-input" minLength={8} required />
          <button type="submit" className="fx-btn-secondary">Update Password</button>
        </form>
      </div>

      <div className="fx-card space-y-4">
        <h2 className="flex items-center gap-2 text-base font-semibold">
          <UserCheck className="h-4 w-4 text-blue-500" /> KYC Verification Simulation
        </h2>
        <form onSubmit={submitKyc} className="grid gap-3 sm:grid-cols-3">
          <select value={docType} onChange={(e) => setDocType(e.target.value)} className="fx-input">
            <option value="PASSPORT">Passport</option>
            <option value="NATIONAL_ID">National ID</option>
            <option value="DRIVERS_LICENSE">Driver's License</option>
            <option value="UTILITY_BILL">Proof of Address</option>
          </select>
          <input type="text" value={docNum} onChange={(e) => setDocNum(e.target.value)} placeholder="Document Number" className="fx-input" required />
          <button type="submit" className="fx-btn-primary">Submit KYC</button>
        </form>
        <div className="space-y-2">
          {kycDocs.map((d) => (
            <div key={d.id} className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-800">
              <div>
                <p className="font-semibold">{d.document_type} · {d.masked_document_number}</p>
                <p className="text-xs text-slate-500">Match Score: {d.simulated_match_score}% · {d.reviewer_notes || "Pending review"}</p>
              </div>
              <StatusBadge value={d.verification_status} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
