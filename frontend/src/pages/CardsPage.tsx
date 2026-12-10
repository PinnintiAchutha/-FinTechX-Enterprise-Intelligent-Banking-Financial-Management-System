import React, { useEffect, useState } from "react";
import { CreditCard, Lock, Unlock, ShoppingBag } from "lucide-react";
import { bankingApi, cardsApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import type { BankAccount, Card } from "../types";

export const CardsPage: React.FC = () => {
  const [cards, setCards] = useState<Card[]>([]);
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [accId, setAccId] = useState("");
  const [cardType, setCardType] = useState<"DEBIT" | "CREDIT">("DEBIT");
  const [network, setNetwork] = useState<"VISA" | "MASTERCARD">("VISA");
  const [merchant, setMerchant] = useState("CloudMart Online");
  const [chargeAmt, setChargeAmt] = useState("95.00");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [cRes, aRes] = await Promise.all([
      cardsApi.listCards(),
      bankingApi.listAccounts({ page_size: 50 }),
    ]);
    setCards(cRes.data.results);
    const active = aRes.data.results.filter(
      (a) => a.account_type === "SAVINGS" || a.account_type === "CURRENT"
    );
    setAccounts(active);
    if (active[0] && !accId) setAccId(active[0].id);
  };

  useEffect(() => {
    load();
  }, []);

  const issue = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await cardsApi.issueCard({
        account_id: accId,
        card_type: cardType,
        network,
        pin: "4321",
        daily_limit: "5000.00",
        credit_limit: "10000.00",
      });
      setMsg("Virtual simulated card issued.");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const simulatePurchase = async (cardId: string) => {
    setMsg("");
    setErr("");
    try {
      await cardsApi.charge(cardId, {
        amount: chargeAmt,
        merchant_name: merchant,
        category: "SHOPPING",
      });
      setMsg(`Simulated $${chargeAmt} purchase at ${merchant}.`);
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Debit & Credit Card Simulation</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Issue simulated Visa/Mastercard cards, manage freeze states, and test card purchases.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {cards.map((c) => (
          <div key={c.id} className="fx-card flex flex-col justify-between space-y-4 bg-gradient-to-br from-slate-900 to-slate-800 text-white">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs uppercase tracking-widest text-blue-400">
                  {c.network} · {c.card_type}
                </p>
                <p className="mt-2 font-mono text-lg tracking-wider">{c.card_number_masked}</p>
              </div>
              <StatusBadge value={c.status} />
            </div>
            <div className="text-xs text-slate-300">
              <p>{c.cardholder_name} · Exp {c.expiry_month}/{c.expiry_year}</p>
              <p>Linked: {c.account_number} · Daily Limit: ${c.daily_limit}</p>
              {c.card_type === "CREDIT" && (
                <p className="mt-1 text-amber-300">
                  Credit Used: ${c.outstanding_credit_balance} / ${c.credit_limit}
                </p>
              )}
            </div>
            <div className="flex flex-wrap gap-2">
              {c.status === "ACTIVE" ? (
                <button
                  type="button"
                  onClick={() => cardsApi.freeze(c.id).then(load)}
                  className="fx-btn-secondary px-2.5 py-1 text-xs"
                >
                  <Lock className="h-3 w-3" /> Freeze
                </button>
              ) : c.status === "FROZEN" ? (
                <button
                  type="button"
                  onClick={() => cardsApi.unfreeze(c.id).then(load)}
                  className="fx-btn-secondary px-2.5 py-1 text-xs"
                >
                  <Unlock className="h-3 w-3" /> Unfreeze
                </button>
              ) : null}
              <button
                type="button"
                onClick={() => simulatePurchase(c.id)}
                className="fx-btn-primary px-2.5 py-1 text-xs"
              >
                <ShoppingBag className="h-3 w-3" /> Charge ${chargeAmt}
              </button>
              {c.card_type === "CREDIT" && Number(c.outstanding_credit_balance) > 0 && (
                <button
                  type="button"
                  onClick={() => cardsApi.repay(c.id, c.outstanding_credit_balance).then(load)}
                  className="fx-btn-secondary px-2.5 py-1 text-xs"
                >
                  Repay Full
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={issue} className="fx-card space-y-3">
          <h2 className="flex items-center gap-2 text-base font-semibold">
            <CreditCard className="h-4 w-4 text-blue-500" /> Issue New Simulated Card
          </h2>
          <select value={accId} onChange={(e) => setAccId(e.target.value)} className="fx-input">
            {accounts.map((a) => (
              <option key={a.id} value={a.id}>
                {a.account_number} (${a.balance})
              </option>
            ))}
          </select>
          <div className="grid grid-cols-2 gap-3">
            <select value={cardType} onChange={(e) => setCardType(e.target.value as "DEBIT" | "CREDIT")} className="fx-input">
              <option value="DEBIT">Debit Card</option>
              <option value="CREDIT">Credit Card</option>
            </select>
            <select value={network} onChange={(e) => setNetwork(e.target.value as "VISA" | "MASTERCARD")} className="fx-input">
              <option value="VISA">Visa</option>
              <option value="MASTERCARD">Mastercard</option>
            </select>
          </div>
          <button type="submit" className="fx-btn-primary">
            Issue Card
          </button>
        </form>

        <div className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Simulated POS / Online Purchase Settings</h2>
          <input
            type="text"
            value={merchant}
            onChange={(e) => setMerchant(e.target.value)}
            placeholder="Merchant Name"
            className="fx-input"
          />
          <input
            type="number"
            value={chargeAmt}
            onChange={(e) => setChargeAmt(e.target.value)}
            placeholder="Purchase Amount"
            className="fx-input"
          />
        </div>
      </div>
    </div>
  );
};
