import React, { useEffect, useState } from "react";
import { Trash2, UserPlus } from "lucide-react";
import { transfersApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import type { Beneficiary } from "../types";

export const BeneficiariesPage: React.FC = () => {
  const [items, setItems] = useState<Beneficiary[]>([]);
  const [nickname, setNickname] = useState("");
  const [accountNumber, setAccountNumber] = useState("");
  const [bankName, setBankName] = useState("FinTechX Core Bank");
  const [ifsc, setIfsc] = useState("FXUS0001");
  const [err, setErr] = useState("");

  const load = async () => {
    const res = await transfersApi.listBeneficiaries();
    setItems(res.data.results);
  };

  useEffect(() => {
    load();
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      await transfersApi.addBeneficiary({
        nickname,
        account_number: accountNumber,
        bank_name: bankName,
        ifsc_or_routing: ifsc,
      });
      setNickname("");
      setAccountNumber("");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Beneficiary Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Maintain verified transfer recipients for fast domestic & internal payouts.
        </p>
      </div>

      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <form onSubmit={handleAdd} className="fx-card grid gap-3 sm:grid-cols-5">
        <input
          type="text"
          value={nickname}
          onChange={(e) => setNickname(e.target.value)}
          placeholder="Recipient Nickname"
          className="fx-input"
          required
        />
        <input
          type="text"
          value={accountNumber}
          onChange={(e) => setAccountNumber(e.target.value)}
          placeholder="Account Number"
          className="fx-input"
          required
        />
        <input
          type="text"
          value={bankName}
          onChange={(e) => setBankName(e.target.value)}
          placeholder="Bank Name"
          className="fx-input"
        />
        <input
          type="text"
          value={ifsc}
          onChange={(e) => setIfsc(e.target.value)}
          placeholder="Routing / IFSC"
          className="fx-input"
        />
        <button type="submit" className="fx-btn-primary">
          <UserPlus className="h-4 w-4" /> Add Recipient
        </button>
      </form>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {items.map((b) => (
          <div key={b.id} className="fx-card flex items-center justify-between">
            <div>
              <h3 className="font-semibold">{b.nickname}</h3>
              <p className="font-mono text-xs text-slate-500">{b.account_number}</p>
              <p className="text-xs text-slate-500">{b.bank_name} · {b.ifsc_or_routing}</p>
              <div className="mt-2">
                <StatusBadge value={b.is_verified ? "VERIFIED" : "PENDING"} />
              </div>
            </div>
            <button
              type="button"
              onClick={() => transfersApi.deleteBeneficiary(b.id).then(load)}
              className="rounded-lg p-2 text-rose-500 hover:bg-rose-500/10"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
