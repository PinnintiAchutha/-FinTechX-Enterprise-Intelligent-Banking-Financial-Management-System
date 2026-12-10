import React, { useEffect, useState } from "react";
import { PlusCircle, ArrowDownCircle, ArrowUpCircle } from "lucide-react";
import { bankingApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import type { BankAccount } from "../types";
import { useAuth } from "../context/AuthContext";

export const AccountsPage: React.FC = () => {
  const { user } = useAuth();
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [newType, setNewType] = useState<"SAVINGS" | "CURRENT">("SAVINGS");
  const [nickname, setNickname] = useState("");
  const [initialDeposit, setInitialDeposit] = useState("1000.00");

  const [fdSource, setFdSource] = useState("");
  const [fdPrincipal, setFdPrincipal] = useState("5000.00");
  const [fdMonths, setFdMonths] = useState(12);

  const [rdSource, setRdSource] = useState("");
  const [rdInstallment, setRdInstallment] = useState("250.00");
  const [rdMonths, setRdMonths] = useState(12);

  const [cashAccountId, setCashAccountId] = useState("");
  const [cashAmount, setCashAmount] = useState("500.00");

  const load = async () => {
    const res = await bankingApi.listAccounts({ page_size: 50 });
    setAccounts(res.data.results);
    const active = res.data.results.find((a) => a.account_type === "SAVINGS" || a.account_type === "CURRENT");
    if (active) {
      setFdSource((prev) => prev || active.id);
      setRdSource((prev) => prev || active.id);
      setCashAccountId((prev) => prev || active.id);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleOpenAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setMsg("");
    try {
      await bankingApi.openAccount({ account_type: newType, initial_deposit: initialDeposit, nickname });
      setMsg(`${newType} account opened successfully.`);
      setNickname("");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const handleCash = async (kind: "deposit" | "withdraw") => {
    if (!cashAccountId) return;
    setErr("");
    setMsg("");
    try {
      if (kind === "deposit") {
        await bankingApi.deposit(cashAccountId, { amount: cashAmount, description: "Dashboard Deposit" });
      } else {
        await bankingApi.withdraw(cashAccountId, { amount: cashAmount, description: "Dashboard Withdrawal" });
      }
      setMsg(`${kind === "deposit" ? "Deposit" : "Withdrawal"} completed.`);
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const handleOpenFD = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setMsg("");
    try {
      await bankingApi.openFD({
        source_account_id: fdSource,
        principal_amount: fdPrincipal,
        tenure_months: fdMonths,
        auto_renew: true,
      });
      setMsg("Fixed Deposit booked.");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const handleOpenRD = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setMsg("");
    try {
      await bankingApi.openRD({
        source_account_id: rdSource,
        monthly_installment: rdInstallment,
        tenure_months: rdMonths,
      });
      setMsg("Recurring Deposit started.");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const fundingAccounts = accounts.filter((a) => a.account_type === "SAVINGS" || a.account_type === "CURRENT");
  const isStaff = user && user.role !== "CUSTOMER";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Accounts & Deposits</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Manage Savings, Current, Fixed Deposit, and Recurring Deposit accounts.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {accounts.map((acc) => (
          <div key={acc.id} className="fx-card space-y-3">
            <div className="flex items-start justify-between">
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-blue-500">
                  {acc.account_type.replace(/_/g, " ")}
                </span>
                <h3 className="text-base font-bold">{acc.nickname || acc.account_number}</h3>
                <p className="font-mono text-xs text-slate-500">{acc.account_number}</p>
              </div>
              <StatusBadge value={acc.status} />
            </div>
            <div>
              <p className="text-xs text-slate-500">Balance</p>
              <p className="text-2xl font-bold">${acc.balance}</p>
              <p className="text-xs text-slate-500">
                APR {acc.interest_rate}% · Overdraft ${acc.overdraft_limit}
              </p>
            </div>
            {acc.fixed_deposit_detail && (
              <p className="rounded bg-slate-100 p-2 text-xs dark:bg-slate-800">
                Maturity: ${acc.fixed_deposit_detail.maturity_amount} on {acc.fixed_deposit_detail.maturity_date}
              </p>
            )}
            {acc.recurring_deposit_detail && (
              <p className="rounded bg-slate-100 p-2 text-xs dark:bg-slate-800">
                Installments: {acc.recurring_deposit_detail.installments_paid}/{acc.recurring_deposit_detail.tenure_months} · Est. Maturity ${acc.recurring_deposit_detail.maturity_amount}
              </p>
            )}
            {isStaff && (
              <div className="flex gap-2 pt-1">
                {acc.status === "ACTIVE" ? (
                  <button
                    type="button"
                    onClick={() => bankingApi.freezeAccount(acc.id, "Staff hold").then(load)}
                    className="fx-btn-secondary px-3 py-1 text-xs"
                  >
                    Freeze
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() => bankingApi.unfreezeAccount(acc.id).then(load)}
                    className="fx-btn-secondary px-3 py-1 text-xs"
                  >
                    Unfreeze
                  </button>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={handleOpenAccount} className="fx-card space-y-3">
          <h2 className="flex items-center gap-2 text-base font-semibold">
            <PlusCircle className="h-4 w-4 text-blue-500" /> Open Savings / Current Account
          </h2>
          <div className="grid grid-cols-2 gap-3">
            <select
              value={newType}
              onChange={(e) => setNewType(e.target.value as "SAVINGS" | "CURRENT")}
              className="fx-input"
            >
              <option value="SAVINGS">Savings Account</option>
              <option value="CURRENT">Current Account</option>
            </select>
            <input
              type="number"
              step="0.01"
              min="0"
              value={initialDeposit}
              onChange={(e) => setInitialDeposit(e.target.value)}
              placeholder="Initial Deposit"
              className="fx-input"
            />
          </div>
          <input
            type="text"
            value={nickname}
            onChange={(e) => setNickname(e.target.value)}
            placeholder="Account Nickname (e.g., Emergency Reserve)"
            className="fx-input"
          />
          <button type="submit" className="fx-btn-primary">
            Open Account
          </button>
        </form>

        <div className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Simulated Cash Deposit / Withdrawal</h2>
          <select
            value={cashAccountId}
            onChange={(e) => setCashAccountId(e.target.value)}
            className="fx-input"
          >
            {fundingAccounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.account_number} (${a.balance})
              </option>
            ))}
          </select>
          <input
            type="number"
            step="0.01"
            min="1"
            value={cashAmount}
            onChange={(e) => setCashAmount(e.target.value)}
            className="fx-input"
          />
          <div className="flex gap-3">
            <button type="button" onClick={() => handleCash("deposit")} className="fx-btn-primary">
              <ArrowDownCircle className="h-4 w-4" /> Deposit
            </button>
            <button type="button" onClick={() => handleCash("withdraw")} className="fx-btn-secondary">
              <ArrowUpCircle className="h-4 w-4" /> Withdraw
            </button>
          </div>
        </div>

        <form onSubmit={handleOpenFD} className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Book Fixed Deposit (FD)</h2>
          <select value={fdSource} onChange={(e) => setFdSource(e.target.value)} className="fx-input">
            {fundingAccounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.account_number} (${a.balance})
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="number"
              min="100"
              value={fdPrincipal}
              onChange={(e) => setFdPrincipal(e.target.value)}
              className="fx-input"
              placeholder="Principal"
            />
            <input
              type="number"
              min="3"
              max="120"
              value={fdMonths}
              onChange={(e) => setFdMonths(Number(e.target.value))}
              className="fx-input"
              placeholder="Tenure (months)"
            />
          </div>
          <button type="submit" className="fx-btn-primary">
            Book Fixed Deposit
          </button>
        </form>

        <form onSubmit={handleOpenRD} className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Start Recurring Deposit (RD)</h2>
          <select value={rdSource} onChange={(e) => setRdSource(e.target.value)} className="fx-input">
            {fundingAccounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.account_number} (${a.balance})
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-3">
            <input
              type="number"
              min="50"
              value={rdInstallment}
              onChange={(e) => setRdInstallment(e.target.value)}
              className="fx-input"
              placeholder="Monthly Installment"
            />
            <input
              type="number"
              min="6"
              max="120"
              value={rdMonths}
              onChange={(e) => setRdMonths(Number(e.target.value))}
              className="fx-input"
              placeholder="Tenure (months)"
            />
          </div>
          <button type="submit" className="fx-btn-primary">
            Start Recurring Deposit
          </button>
        </form>
      </div>
    </div>
  );
};
