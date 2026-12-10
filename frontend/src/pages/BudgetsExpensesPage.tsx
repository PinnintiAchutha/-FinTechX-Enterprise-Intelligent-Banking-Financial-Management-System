import React, { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { financeApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import type { BudgetSummaryItem, Expense } from "../types";

const CATEGORIES = [
  "HOUSING",
  "GROCERIES",
  "DINING",
  "UTILITIES",
  "TRANSPORT",
  "SHOPPING",
  "HEALTHCARE",
  "ENTERTAINMENT",
  "TRAVEL",
];

export const BudgetsExpensesPage: React.FC = () => {
  const [summary, setSummary] = useState<BudgetSummaryItem[]>([]);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [breakdown, setBreakdown] = useState<{ category: string; total: number }[]>([]);

  const [bCat, setBCat] = useState("DINING");
  const [bLimit, setBLimit] = useState("600.00");

  const [eCat, setECat] = useState("DINING");
  const [eMerchant, setEMerchant] = useState("Artisan Cafe");
  const [eAmount, setEAmount] = useState("42.50");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [sumRes, expRes, brkRes] = await Promise.all([
      financeApi.budgetSummary(),
      financeApi.listExpenses({ page_size: 20 }),
      financeApi.categoryBreakdown(),
    ]);
    setSummary(sumRes.data.budgets || []);
    setExpenses(expRes.data.results);
    setBreakdown(
      (brkRes.data || []).map((r) => ({ category: r.category, total: Number(r.total) }))
    );
  };

  useEffect(() => {
    load();
  }, []);

  const saveBudget = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    const now = new Date();
    try {
      await financeApi.createBudget({
        category: bCat,
        month: now.getMonth() + 1,
        year: now.getFullYear(),
        limit_amount: bLimit,
        alert_threshold_percent: 80,
      });
      setMsg(`Budget created for ${bCat}.`);
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const addExpense = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await financeApi.recordExpense({
        category: eCat,
        merchant: eMerchant,
        amount: eAmount,
      });
      setMsg("Expense recorded.");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Budgets, Expenses & Spending Analytics</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Track monthly category caps, trigger proactive budget alerts, and inspect spending trends.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="fx-card space-y-4">
          <h2 className="text-base font-semibold">Monthly Budget Utilization</h2>
          {summary.length === 0 ? (
            <p className="text-xs text-slate-500">No budgets set for this month yet.</p>
          ) : (
            <div className="space-y-3">
              {summary.map((b) => (
                <div key={b.id} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold">{b.category}</span>
                    <div className="flex items-center gap-2">
                      <span>
                        ${b.spent_amount} / ${b.limit_amount} ({b.utilization_percent}%)
                      </span>
                      <StatusBadge value={b.status} />
                    </div>
                  </div>
                  <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
                    <div
                      className={`h-full rounded-full ${
                        b.status === "EXCEEDED"
                          ? "bg-rose-500"
                          : b.status === "WARNING"
                          ? "bg-amber-500"
                          : "bg-emerald-500"
                      }`}
                      style={{ width: `${Math.min(100, b.utilization_percent)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="fx-card">
          <h2 className="mb-4 text-base font-semibold">Category Spend Breakdown</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={breakdown}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="category" tick={{ fontSize: 10 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="total" fill="#2563eb" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={saveBudget} className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Set Monthly Budget</h2>
          <div className="grid grid-cols-2 gap-3">
            <select value={bCat} onChange={(e) => setBCat(e.target.value)} className="fx-input">
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <input type="number" step="0.01" value={bLimit} onChange={(e) => setBLimit(e.target.value)} className="fx-input" />
          </div>
          <button type="submit" className="fx-btn-primary">Create Budget</button>
        </form>

        <form onSubmit={addExpense} className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Log Expense</h2>
          <div className="grid grid-cols-3 gap-3">
            <select value={eCat} onChange={(e) => setECat(e.target.value)} className="fx-input">
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <input type="text" value={eMerchant} onChange={(e) => setEMerchant(e.target.value)} placeholder="Merchant" className="fx-input" required />
            <input type="number" step="0.01" value={eAmount} onChange={(e) => setEAmount(e.target.value)} className="fx-input" required />
          </div>
          <button type="submit" className="fx-btn-primary">Record Expense</button>
        </form>
      </div>

      <div className="fx-card space-y-2">
        <h2 className="text-base font-semibold">Recent Expenses</h2>
        {expenses.map((ex) => (
          <div key={ex.id} className="flex items-center justify-between border-b border-slate-100 py-2 text-sm last:border-0 dark:border-slate-800">
            <div>
              <p className="font-medium">{ex.merchant}</p>
              <p className="text-xs text-slate-500">{ex.category} · {ex.expense_date}</p>
            </div>
            <span className="font-semibold">${ex.amount}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
