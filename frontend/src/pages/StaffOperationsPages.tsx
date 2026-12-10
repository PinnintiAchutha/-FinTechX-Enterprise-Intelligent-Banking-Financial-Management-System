import React, { useEffect, useState } from "react";
import { CheckCircle, XCircle, Play, FileCheck2 } from "lucide-react";
import { customersApi, ledgerApi, operationsApi, orgApi, riskApi } from "../api/endpoints";
import { StatusBadge } from "../components/StatusBadge";
import type { Branch, FraudAlert, KYCDocument } from "../types";

export const KYCReviewPage: React.FC = () => {
  const [docs, setDocs] = useState<KYCDocument[]>([]);
  const load = () => customersApi.listKYC().then((res) => setDocs(res.data.results));
  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">KYC Compliance Queue</h1>
      <div className="space-y-3">
        {docs.map((d) => (
          <div key={d.id} className="fx-card flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="font-bold">{d.document_type} · {d.masked_document_number}</p>
              <p className="text-xs text-slate-500">
                Simulated Match Score: {d.simulated_match_score}% · Country: {d.issuing_country}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <StatusBadge value={d.verification_status} />
              {d.verification_status === "UNDER_REVIEW" && (
                <>
                  <button
                    type="button"
                    onClick={() => customersApi.reviewKYC(d.id, "VERIFIED", "Approved by staff").then(load)}
                    className="fx-btn-primary px-3 py-1 text-xs"
                  >
                    <CheckCircle className="h-3.5 w-3.5" /> Verify
                  </button>
                  <button
                    type="button"
                    onClick={() => customersApi.reviewKYC(d.id, "REJECTED", "Document mismatch").then(load)}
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
  );
};

export const FraudCompliancePage: React.FC = () => {
  const [alerts, setAlerts] = useState<FraudAlert[]>([]);
  const [reports, setReports] = useState<Record<string, any>[]>([]);

  const load = async () => {
    const [aRes, cRes] = await Promise.all([riskApi.listFraudAlerts(), riskApi.listCompliance()]);
    setAlerts(aRes.data.results);
    setReports(cRes.data.results);
  };
  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">Fraud Alerts & Regulatory Compliance</h1>
        <button
          type="button"
          onClick={() => riskApi.generateCompliance("AML_SUMMARY").then(load)}
          className="fx-btn-primary text-xs"
        >
          <FileCheck2 className="h-4 w-4" /> Generate AML Compliance Report
        </button>
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Real-Time ML Fraud Alerts</h2>
        {alerts.length === 0 ? (
          <p className="text-xs text-slate-500">No fraud alerts raised.</p>
        ) : (
          alerts.map((a) => (
            <div key={a.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-3 dark:border-slate-800">
              <div>
                <p className="font-semibold">
                  {a.alert_reference} · {a.customer_name} · ${a.amount} (Risk: {a.risk_score})
                </p>
                <p className="text-xs text-slate-500">{(a.reasons || []).join(" · ")}</p>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge value={a.severity} />
                <StatusBadge value={a.status} />
                {a.status === "OPEN" && (
                  <>
                    <button
                      type="button"
                      onClick={() => riskApi.resolveFraudAlert(a.id, "FALSE_POSITIVE", "Cleared by analyst").then(load)}
                      className="fx-btn-secondary px-2.5 py-1 text-xs"
                    >
                      False Positive
                    </button>
                    <button
                      type="button"
                      onClick={() => riskApi.resolveFraudAlert(a.id, "CONFIRMED_FRAUD", "Confirmed fraudulent").then(load)}
                      className="fx-btn-primary bg-rose-600 px-2.5 py-1 text-xs hover:bg-rose-700"
                    >
                      Confirm Fraud
                    </button>
                  </>
                )}
              </div>
            </div>
          ))
        )}
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Compliance Reports</h2>
        {reports.map((r) => (
          <div key={r.id} className="flex flex-wrap items-center justify-between rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-800">
            <div>
              <p className="font-bold">{r.report_number} · {r.report_type}</p>
              <p className="text-xs text-slate-500">
                {r.period_start} to {r.period_end} · High-Value Txs: {r.high_value_tx_count} · Flagged: {r.flagged_tx_count} · Pending KYC: {r.pending_kyc_count}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const LedgerReconciliationPage: React.FC = () => {
  const [accounts, setAccounts] = useState<Record<string, any>[]>([]);
  const [recons, setRecons] = useState<Record<string, any>[]>([]);
  const [audits, setAudits] = useState<Record<string, any>[]>([]);

  const load = async () => {
    const [aRes, rRes, lRes] = await Promise.all([
      ledgerApi.listAccounts(),
      ledgerApi.listReconciliations(),
      operationsApi.listAuditLogs({ page_size: 15 }),
    ]);
    setAccounts(aRes.data.results);
    setRecons(rRes.data.results);
    setAudits(lRes.data.results);
  };
  useEffect(() => {
    load();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Double-Entry Ledger & Reconciliation</h1>
        <button
          type="button"
          onClick={() => ledgerApi.runReconciliation("Operator console trigger").then(load)}
          className="fx-btn-primary text-xs"
        >
          <Play className="h-4 w-4" /> Run Reconciliation Now
        </button>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {accounts.map((acc) => (
          <div key={acc.id} className="fx-card">
            <p className="text-xs font-semibold text-blue-500">{acc.code}</p>
            <p className="text-sm font-medium">{acc.name}</p>
            <p className="mt-2 text-xl font-bold">${acc.balance}</p>
            <p className="text-xs text-slate-500">{acc.category}</p>
          </div>
        ))}
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Reconciliation History</h2>
        {recons.map((r) => (
          <div key={r.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 p-3 text-sm dark:border-slate-800">
            <div>
              <p className="font-bold">{r.run_reference} · {r.reconciliation_date}</p>
              <p className="text-xs text-slate-500">
                Debits: ${r.total_debits} · Credits: ${r.total_credits} · Subledger: ${r.customer_subledger_total} · GL Deposits: ${r.gl_deposits_total} · Variance: ${r.variance_amount}
              </p>
            </div>
            <StatusBadge value={r.status} />
          </div>
        ))}
      </div>

      <div className="fx-card space-y-2">
        <h2 className="text-base font-semibold">Recent Immutable Audit Logs</h2>
        {audits.map((a) => (
          <div key={a.id} className="flex items-center justify-between border-b border-slate-100 py-2 text-xs last:border-0 dark:border-slate-800">
            <span>
              <strong className="text-blue-500">{a.action}</strong> · {a.resource_type} ({a.resource_id})
            </span>
            <span className="text-slate-500">{a.actor_email || "system"}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export const OrganizationPage: React.FC = () => {
  const [branches, setBranches] = useState<Branch[]>([]);
  const [employees, setEmployees] = useState<Record<string, any>[]>([]);

  useEffect(() => {
    Promise.all([orgApi.listBranches(), orgApi.listEmployees()]).then(([bRes, eRes]) => {
      setBranches(bRes.data.results);
      setEmployees(eRes.data.results);
    });
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Branches & Employee Directory</h1>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {branches.map((b) => (
          <div key={b.id} className="fx-card space-y-1">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-blue-500">{b.code}</span>
              <StatusBadge value={b.is_active ? "ACTIVE" : "CLOSED"} />
            </div>
            <h3 className="font-bold">{b.name}</h3>
            <p className="text-xs text-slate-500">{b.city}, {b.state} · Routing: {b.ifsc_or_routing}</p>
            <p className="text-xs text-slate-500">Staff: {b.employee_count} · Customers: {b.customer_count}</p>
          </div>
        ))}
      </div>

      <div className="fx-card space-y-2">
        <h2 className="text-base font-semibold">Bank Staff</h2>
        {employees.map((e) => (
          <div key={e.id} className="flex items-center justify-between border-b border-slate-100 py-2 text-sm last:border-0 dark:border-slate-800">
            <div>
              <p className="font-semibold">{e.full_name} ({e.employee_code})</p>
              <p className="text-xs text-slate-500">{e.designation} · {e.department} · {e.branch_name}</p>
            </div>
            <StatusBadge value={e.role} />
          </div>
        ))}
      </div>
    </div>
  );
};
