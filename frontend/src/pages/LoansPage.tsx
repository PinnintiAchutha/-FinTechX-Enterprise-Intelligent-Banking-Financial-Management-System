import React, { useEffect, useState } from "react";
import { Calculator, CheckCircle, XCircle } from "lucide-react";
import { bankingApi, loansApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { StatusBadge } from "../components/StatusBadge";
import type { BankAccount, Loan, LoanApplication, LoanProduct } from "../types";
import { useAuth } from "../context/AuthContext";

export const LoansPage: React.FC = () => {
  const { user } = useAuth();
  const [products, setProducts] = useState<LoanProduct[]>([]);
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [applications, setApplications] = useState<LoanApplication[]>([]);
  const [loans, setLoans] = useState<Loan[]>([]);

  const [calcPrincipal, setCalcPrincipal] = useState("25000");
  const [calcRate, setCalcRate] = useState("9.5");
  const [calcMonths, setCalcMonths] = useState(36);
  const [emiResult, setEmiResult] = useState<Record<string, any> | null>(null);

  const [selectedProd, setSelectedProd] = useState("");
  const [disbAcc, setDisbAcc] = useState("");
  const [reqAmount, setReqAmount] = useState("10000");
  const [tenure, setTenure] = useState(24);
  const [purpose, setPurpose] = useState("Home Improvement");
  const [income, setIncome] = useState("110000");
  const [debt, setDebt] = useState("400");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const load = async () => {
    const [pRes, aRes, appRes, lRes] = await Promise.all([
      loansApi.listProducts(),
      bankingApi.listAccounts({ page_size: 50 }),
      loansApi.listApplications(),
      loansApi.listLoans(),
    ]);
    setProducts(pRes.data.results);
    if (pRes.data.results[0] && !selectedProd) setSelectedProd(pRes.data.results[0].id);
    const active = aRes.data.results.filter(
      (a) => a.account_type === "SAVINGS" || a.account_type === "CURRENT"
    );
    setAccounts(active);
    if (active[0] && !disbAcc) setDisbAcc(active[0].id);
    setApplications(appRes.data.results);
    setLoans(lRes.data.results);
  };

  useEffect(() => {
    load();
  }, []);

  const runCalc = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await loansApi.calculateEMI({
      principal: calcPrincipal,
      annual_interest_rate: calcRate,
      tenure_months: calcMonths,
    });
    setEmiResult(res.data);
  };

  const applyLoan = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setMsg("");
    try {
      await loansApi.apply({
        product: selectedProd,
        disbursement_account: disbAcc,
        requested_amount: reqAmount,
        tenure_months: tenure,
        purpose,
        annual_income_declared: income,
        existing_monthly_debt: debt,
      });
      setMsg("Loan application submitted with AI eligibility scoring.");
      await load();
    } catch (e) {
      setErr(extractErrorMessage(e));
    }
  };

  const isStaff = user && user.role !== "CUSTOMER";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Loans & Interactive EMI Calculator</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Reducing-balance amortization calculator, ML loan eligibility scoring, and EMI repayment.
        </p>
      </div>

      {msg && <div className="rounded-lg bg-emerald-500/15 p-3 text-sm text-emerald-500">{msg}</div>}
      {err && <div className="rounded-lg bg-rose-500/15 p-3 text-sm text-rose-500">{err}</div>}

      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={runCalc} className="fx-card space-y-3">
          <h2 className="flex items-center gap-2 text-base font-semibold">
            <Calculator className="h-4 w-4 text-blue-500" /> EMI Calculator
          </h2>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="mb-1 block text-xs text-slate-500">Principal ($)</label>
              <input type="number" value={calcPrincipal} onChange={(e) => setCalcPrincipal(e.target.value)} className="fx-input" />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-500">Rate (% p.a.)</label>
              <input type="number" step="0.1" value={calcRate} onChange={(e) => setCalcRate(e.target.value)} className="fx-input" />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-500">Tenure (mo)</label>
              <input type="number" value={calcMonths} onChange={(e) => setCalcMonths(Number(e.target.value))} className="fx-input" />
            </div>
          </div>
          <button type="submit" className="fx-btn-primary">
            Calculate EMI
          </button>
          {emiResult && (
            <div className="grid grid-cols-3 gap-3 rounded-lg bg-slate-100 p-3 text-sm dark:bg-slate-800">
              <div>
                <p className="text-xs text-slate-500">Monthly EMI</p>
                <p className="font-bold text-blue-500">${emiResult.monthly_emi}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Total Interest</p>
                <p className="font-bold">${emiResult.total_interest}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Total Payable</p>
                <p className="font-bold">${emiResult.total_payable}</p>
              </div>
            </div>
          )}
        </form>

        <form onSubmit={applyLoan} className="fx-card space-y-3">
          <h2 className="text-base font-semibold">Apply for a Loan</h2>
          <div className="grid grid-cols-2 gap-3">
            <select value={selectedProd} onChange={(e) => setSelectedProd(e.target.value)} className="fx-input">
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} ({p.annual_interest_rate}%)
                </option>
              ))}
            </select>
            <select value={disbAcc} onChange={(e) => setDisbAcc(e.target.value)} className="fx-input">
              {accounts.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.account_number}
                </option>
              ))}
            </select>
            <input type="number" value={reqAmount} onChange={(e) => setReqAmount(e.target.value)} placeholder="Amount" className="fx-input" />
            <input type="number" value={tenure} onChange={(e) => setTenure(Number(e.target.value))} placeholder="Months" className="fx-input" />
            <input type="number" value={income} onChange={(e) => setIncome(e.target.value)} placeholder="Annual Income" className="fx-input" />
            <input type="number" value={debt} onChange={(e) => setDebt(e.target.value)} placeholder="Existing Monthly Debt" className="fx-input" />
          </div>
          <input type="text" value={purpose} onChange={(e) => setPurpose(e.target.value)} placeholder="Loan Purpose" className="fx-input" />
          <button type="submit" className="fx-btn-primary">
            Submit Loan Application
          </button>
        </form>
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Loan Applications</h2>
        <div className="space-y-2">
          {applications.map((app) => (
            <div key={app.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-3 dark:border-slate-800">
              <div>
                <p className="font-semibold">
                  {app.application_number} · {app.product_name} · ${app.requested_amount} ({app.tenure_months}m)
                </p>
                <p className="text-xs text-slate-500">
                  {app.customer_name} · ML Eligibility: {(Number(app.ml_eligibility_score) * 100).toFixed(1)}% ({app.ml_recommended_decision})
                </p>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge value={app.status} />
                {isStaff && app.status === "PENDING" && (
                  <>
                    <button
                      type="button"
                      onClick={() => loansApi.decideApplication(app.id, "APPROVE", "Approved by officer").then(load)}
                      className="fx-btn-primary px-3 py-1 text-xs"
                    >
                      <CheckCircle className="h-3.5 w-3.5" /> Approve & Disburse
                    </button>
                    <button
                      type="button"
                      onClick={() => loansApi.decideApplication(app.id, "REJECT", "Policy reject").then(load)}
                      className="fx-btn-secondary px-3 py-1 text-xs text-rose-500"
                    >
                      <XCircle className="h-3.5 w-3.5" /> Reject
                    </button>
                  </>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Active Loans & EMI Repayment</h2>
        {loans.map((loan) => (
          <div key={loan.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-4 dark:border-slate-800">
            <div>
              <p className="font-bold">
                {loan.loan_number} · {loan.product_name}
              </p>
              <p className="text-xs text-slate-500">
                Principal: ${loan.principal_amount} · Outstanding: ${loan.outstanding_principal} · EMI: ${loan.emi_amount}/mo · Next Due: {loan.next_due_date || "Paid Off"}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <StatusBadge value={loan.status} />
              {loan.status === "ACTIVE" && (
                <button
                  type="button"
                  onClick={() => loansApi.payEMI(loan.id).then(load)}
                  className="fx-btn-primary px-3 py-1.5 text-xs"
                >
                  Pay Next EMI (${loan.emi_amount})
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
