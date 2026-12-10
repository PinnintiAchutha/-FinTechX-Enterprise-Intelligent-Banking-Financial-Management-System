import React, { useEffect, useState } from "react";
import { FileText, Download } from "lucide-react";
import { bankingApi } from "../api/endpoints";
import { apiClient } from "../api/client";
import type { BankAccount } from "../types";

export const StatementsPage: React.FC = () => {
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [statements, setStatements] = useState<Record<string, any>[]>([]);
  const [selectedAcc, setSelectedAcc] = useState("");
  const [msg, setMsg] = useState("");

  const load = async () => {
    const [aRes, sRes] = await Promise.all([
      bankingApi.listAccounts({ page_size: 50 }),
      bankingApi.listStatements(),
    ]);
    setAccounts(aRes.data.results);
    if (aRes.data.results[0] && !selectedAcc) setSelectedAcc(aRes.data.results[0].id);
    setStatements(sRes.data.results);
  };

  useEffect(() => {
    load();
  }, []);

  const generate = async () => {
    if (!selectedAcc) return;
    await bankingApi.generateStatement(selectedAcc, {});
    setMsg("Account statement generated.");
    await load();
  };

  const downloadPdf = async (id: string, stmtNum: string) => {
    const res = await apiClient.get(`/banking/statements/${id}/pdf/`, { responseType: "blob" });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${stmtNum}.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Account Statements</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Generate point-in-time statements and download PDF reports.
        </p>
      </div>
      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}

      <div className="fx-card flex flex-wrap items-center gap-3">
        <select value={selectedAcc} onChange={(e) => setSelectedAcc(e.target.value)} className="fx-input max-w-sm">
          {accounts.map((a) => (
            <option key={a.id} value={a.id}>
              {a.account_number} ({a.account_type})
            </option>
          ))}
        </select>
        <button type="button" onClick={generate} className="fx-btn-primary">
          <FileText className="h-4 w-4" /> Generate 30-Day Statement
        </button>
      </div>

      <div className="space-y-3">
        {statements.map((s) => (
          <div key={s.id} className="fx-card flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="font-bold">{s.statement_number} · {s.account_number}</p>
              <p className="text-xs text-slate-500">
                {s.period_start} to {s.period_end} · Opening ${s.opening_balance} · Credits ${s.total_credits} · Debits ${s.total_debits} · Closing ${s.closing_balance}
              </p>
            </div>
            <button
              type="button"
              onClick={() => downloadPdf(s.id, s.statement_number)}
              className="fx-btn-secondary text-xs"
            >
              <Download className="h-4 w-4" /> Download PDF
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
