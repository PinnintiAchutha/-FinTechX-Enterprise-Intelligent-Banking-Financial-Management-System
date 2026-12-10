import React, { useEffect, useState } from "react";
import { Send, Clock } from "lucide-react";
import { bankingApi, transfersApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { DataTable } from "../components/DataTable";
import { StatusBadge } from "../components/StatusBadge";
import type { BankAccount, Beneficiary, ScheduledTransfer, Transaction } from "../types";

export const TransfersPage: React.FC = () => {
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [beneficiaries, setBeneficiaries] = useState<Beneficiary[]>([]);
  const [txs, setTxs] = useState<Transaction[]>([]);
  const [scheduled, setScheduled] = useState<ScheduledTransfer[]>([]);
  const [search, setSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  const [sourceId, setSourceId] = useState("");
  const [destNum, setDestNum] = useState("");
  const [amount, setAmount] = useState("250.00");
  const [description, setDescription] = useState("Simulated Transfer");
  const [frequency, setFrequency] = useState<"ONCE" | "WEEKLY" | "MONTHLY">("MONTHLY");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const loadMeta = async () => {
    const [accRes, benRes, schRes] = await Promise.all([
      bankingApi.listAccounts({ page_size: 50 }),
      transfersApi.listBeneficiaries(),
      transfersApi.listScheduled(),
    ]);
    const active = accRes.data.results.filter(
      (a) => a.account_type === "SAVINGS" || a.account_type === "CURRENT"
    );
    setAccounts(active);
    if (active[0] && !sourceId) setSourceId(active[0].id);
    setBeneficiaries(benRes.data.results);
    setScheduled(schRes.data.results);
  };

  const loadTxs = async () => {
    const params: Record<string, string | number> = { page, page_size: 10 };
    if (search) params.search = search;
    if (typeFilter) params.transaction_type = typeFilter;
    const res = await transfersApi.listTransactions(params);
    setTxs(res.data.results);
    setTotalPages(res.data.total_pages || 1);
  };

  useEffect(() => {
    loadMeta();
  }, []);

  useEffect(() => {
    loadTxs();
  }, [page, search, typeFilter]);

  const handleTransfer = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      const idemKey = `ui-trf-${crypto.randomUUID()}`;
      const res = await transfersApi.executeTransfer({
        source_account_id: sourceId,
        destination_account_number: destNum.trim(),
        amount,
        description,
        idempotency_key: idemKey,
        channel: "WEB",
      });
      setMsg(`Transfer ${res.data.transfer_reference} completed (Risk Score: ${res.data.risk_score}).`);
      await Promise.all([loadMeta(), loadTxs()]);
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const handleSchedule = async () => {
    setMsg("");
    setErr("");
    try {
      const nextRun = new Date(Date.now() + 86400000).toISOString();
      await transfersApi.createScheduled({
        source_account: sourceId,
        destination_account_number: destNum.trim(),
        amount,
        frequency,
        next_run_at: nextRun,
        description: `Scheduled: ${description}`,
      });
      setMsg("Scheduled transfer created.");
      await loadMeta();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Money Transfers & Transaction History</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Atomic transfers with idempotency keys, real-time ML fraud screening, and recurring schedules.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <div className="grid gap-6 lg:grid-cols-3">
        <form onSubmit={handleTransfer} className="fx-card space-y-3 lg:col-span-2">
          <h2 className="flex items-center gap-2 text-base font-semibold">
            <Send className="h-4 w-4 text-blue-500" /> Execute Atomic Transfer
          </h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs text-slate-500">From Account</label>
              <select value={sourceId} onChange={(e) => setSourceId(e.target.value)} className="fx-input">
                {accounts.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.account_number} (${a.balance})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-500">Quick Fill Beneficiary</label>
              <select
                onChange={(e) => e.target.value && setDestNum(e.target.value)}
                className="fx-input"
                defaultValue=""
              >
                <option value="">Select saved beneficiary...</option>
                {beneficiaries.map((b) => (
                  <option key={b.id} value={b.account_number}>
                    {b.nickname} ({b.account_number})
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs text-slate-500">Destination Account #</label>
              <input
                type="text"
                value={destNum}
                onChange={(e) => setDestNum(e.target.value)}
                placeholder="FX10..."
                className="fx-input"
                required
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-500">Amount ($)</label>
              <input
                type="number"
                step="0.01"
                min="1"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                className="fx-input"
                required
              />
            </div>
          </div>

          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Transfer memo"
            className="fx-input"
          />

          <div className="flex flex-wrap items-center gap-3">
            <button type="submit" className="fx-btn-primary">
              Send Now
            </button>
            <select
              value={frequency}
              onChange={(e) => setFrequency(e.target.value as "ONCE" | "WEEKLY" | "MONTHLY")}
              className="fx-input w-auto"
            >
              <option value="ONCE">Once</option>
              <option value="WEEKLY">Weekly</option>
              <option value="MONTHLY">Monthly</option>
            </select>
            <button type="button" onClick={handleSchedule} className="fx-btn-secondary">
              <Clock className="h-4 w-4" /> Schedule Recurring
            </button>
          </div>
        </form>

        <div className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Scheduled Transfers</h2>
          {scheduled.length === 0 ? (
            <p className="text-xs text-slate-500">No scheduled transfers yet.</p>
          ) : (
            <div className="space-y-2">
              {scheduled.map((s) => (
                <div
                  key={s.id}
                  className="flex items-center justify-between rounded-lg border border-slate-200 p-2.5 text-xs dark:border-slate-800"
                >
                  <div>
                    <p className="font-semibold">${s.amount} → {s.destination_account_number}</p>
                    <p className="text-slate-500">{s.frequency} · Runs: {s.executions_count}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => transfersApi.toggleScheduledPause(s.id).then(loadMeta)}
                    className="fx-btn-secondary px-2 py-1 text-[11px]"
                  >
                    {s.status}
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="fx-card space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-base font-semibold">Transaction Ledger</h2>
          <select
            value={typeFilter}
            onChange={(e) => {
              setPage(1);
              setTypeFilter(e.target.value);
            }}
            className="fx-input w-48"
          >
            <option value="">All Types</option>
            <option value="DEPOSIT">Deposit</option>
            <option value="WITHDRAWAL">Withdrawal</option>
            <option value="TRANSFER_OUT">Transfer Out</option>
            <option value="TRANSFER_IN">Transfer In</option>
            <option value="CARD_CHARGE">Card Charge</option>
            <option value="PAYMENT_GATEWAY">Payment Gateway</option>
            <option value="EMI_PAYMENT">EMI Payment</option>
            <option value="REFUND">Refund</option>
          </select>
        </div>

        <DataTable
          data={txs}
          searchValue={search}
          onSearchChange={(val) => {
            setPage(1);
            setSearch(val);
          }}
          searchPlaceholder="Search by reference, account, or memo..."
          page={page}
          totalPages={totalPages}
          onPageChange={setPage}
          columns={[
            { header: "Reference", render: (r) => <span className="font-mono text-xs">{r.reference}</span> },
            { header: "Account", render: (r) => <span className="font-mono text-xs">{r.account_number}</span> },
            { header: "Type", render: (r) => <StatusBadge value={r.transaction_type} /> },
            { header: "Amount", render: (r) => <span className="font-semibold">${r.amount}</span> },
            { header: "Balance After", render: (r) => `$${r.balance_after}` },
            { header: "Risk", render: (r) => (r.is_flagged ? <StatusBadge value="HIGH" /> : "Low") },
            { header: "Description", render: (r) => <span className="text-xs text-slate-500">{r.description}</span> },
          ]}
        />
      </div>
    </div>
  );
};
