import React, { useEffect, useState } from "react";
import { RotateCcw, CreditCard } from "lucide-react";
import { bankingApi, paymentsApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import type { BankAccount, PaymentGatewayTx } from "../types";

export const PaymentsRefundsPage: React.FC = () => {
  const [payments, setPayments] = useState<PaymentGatewayTx[]>([]);
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [accId, setAccId] = useState("");
  const [merchant, setMerchant] = useState("CloudHosting Pro");
  const [category, setCategory] = useState("UTILITIES");
  const [amount, setAmount] = useState("120.00");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [pRes, aRes] = await Promise.all([
      paymentsApi.listPayments(),
      bankingApi.listAccounts({ page_size: 50 }),
    ]);
    setPayments(pRes.data.results);
    const active = aRes.data.results.filter(
      (a) => a.account_type === "SAVINGS" || a.account_type === "CURRENT"
    );
    setAccounts(active);
    if (active[0] && !accId) setAccId(active[0].id);
  };

  useEffect(() => {
    load();
  }, []);

  const submitPayment = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await paymentsApi.createPayment({
        account_id: accId,
        merchant_name: merchant,
        merchant_category: category,
        amount,
        gateway_provider: "FinTechXPay",
        idempotency_key: `pay-${crypto.randomUUID()}`,
      });
      setMsg("Simulated merchant gateway payment captured.");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const refundRemaining = async (p: PaymentGatewayTx) => {
    setMsg("");
    setErr("");
    try {
      const rem = (Number(p.amount) - Number(p.refunded_amount)).toFixed(2);
      await paymentsApi.refundPayment(p.id, { amount: rem, reason: "Customer refund request" });
      setMsg(`Refunded $${rem} for ${p.payment_reference}.`);
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Payment Gateway & Refund Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Simulated checkout authorizations, double-entry clearing settlement, and refunds.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <form onSubmit={submitPayment} className="fx-card grid gap-3 sm:grid-cols-5">
        <select value={accId} onChange={(e) => setAccId(e.target.value)} className="fx-input">
          {accounts.map((a) => (
            <option key={a.id} value={a.id}>
              {a.account_number} (${a.balance})
            </option>
          ))}
        </select>
        <input type="text" value={merchant} onChange={(e) => setMerchant(e.target.value)} placeholder="Merchant" className="fx-input" required />
        <select value={category} onChange={(e) => setCategory(e.target.value)} className="fx-input">
          <option value="SHOPPING">Shopping</option>
          <option value="UTILITIES">Utilities</option>
          <option value="DINING">Dining</option>
          <option value="TRAVEL">Travel</option>
          <option value="GROCERIES">Groceries</option>
        </select>
        <input type="number" step="0.01" min="1" value={amount} onChange={(e) => setAmount(e.target.value)} className="fx-input" required />
        <button type="submit" className="fx-btn-primary">
          <CreditCard className="h-4 w-4" /> Pay Merchant
        </button>
      </form>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Gateway Transactions</h2>
        <div className="space-y-2">
          {payments.map((p) => {
            const refundable = Number(p.amount) - Number(p.refunded_amount);
            return (
              <div key={p.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                <div>
                  <p className="font-semibold">
                    {p.payment_reference} · {p.merchant_name} (${p.amount})
                  </p>
                  <p className="text-xs text-slate-500">
                    Account: {p.account_number} · Category: {p.merchant_category} · Refunded: ${p.refunded_amount}
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <StatusBadge value={p.status} />
                  {refundable > 0 && (
                    <button
                      type="button"
                      onClick={() => refundRemaining(p)}
                      className="fx-btn-secondary px-3 py-1 text-xs"
                    >
                      <RotateCcw className="h-3.5 w-3.5" /> Refund ${refundable.toFixed(2)}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
