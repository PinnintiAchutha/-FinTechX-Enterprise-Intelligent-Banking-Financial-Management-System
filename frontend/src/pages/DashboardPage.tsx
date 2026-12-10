import React, { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Building2,
  CreditCard,
  Landmark,
  ShieldCheck,
  TrendingUp,
  Users,
  Wallet,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { analyticsApi } from "../api/endpoints";
import { StatCard } from "../components/StatCard";
import { StatusBadge } from "../components/StatusBadge";
import { useAuth } from "../context/AuthContext";

const CHART_COLORS = ["#2563eb", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"];

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi
      .dashboard()
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="p-8 text-sm text-slate-500">Loading role-specific dashboard...</div>;
  }

  if (!data) {
    return <div className="p-8 text-sm text-rose-500">Unable to load dashboard analytics.</div>;
  }

  if (user?.role === "ADMIN") {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold">System Administrator Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Bank-wide liquidity, general ledger balances, user roles, and reconciliation posture.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard title="Total Deposits" value={`$${data.total_deposits}`} icon={Landmark} accent="emerald" />
          <StatCard title="Active Loan Book" value={`$${data.total_loan_book}`} icon={Wallet} accent="blue" />
          <StatCard title="Transaction Volume" value={`$${data.total_transaction_volume}`} icon={Activity} accent="indigo" />
          <StatCard
            title="Reconciliation"
            value={data.latest_reconciliation_status}
            subtitle={`${data.open_fraud_alerts} open fraud alerts`}
            icon={ShieldCheck}
            accent="amber"
          />
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <div className="fx-card">
            <h2 className="mb-4 text-base font-semibold">General Ledger Balances</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.ledger_accounts || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.2} />
                  <XAxis dataKey="code" tick={{ fontSize: 10 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="balance" fill="#2563eb" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="fx-card">
            <h2 className="mb-4 text-base font-semibold">Users by Banking Role</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.users_by_role || []}
                    dataKey="count"
                    nameKey="role"
                    cx="50%"
                    cy="50%"
                    outerRadius={95}
                    label
                  >
                    {(data.users_by_role || []).map((_: any, i: number) => (
                      <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (user?.role === "RISK_ANALYST") {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold">Risk & Fraud Analyst Command Center</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Real-time ML fraud detection telemetry, customer risk tiers, and credit score distribution.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard title="Open Fraud Alerts" value={data.open_fraud_alerts} icon={AlertTriangle} accent="rose" />
          <StatCard title="Confirmed Fraud" value={data.confirmed_fraud_cases} icon={ShieldCheck} accent="amber" />
          <StatCard title="Flagged Transactions" value={data.flagged_transactions_count} icon={Activity} accent="indigo" />
          <StatCard title="Avg Credit Score" value={data.average_credit_score} icon={TrendingUp} accent="emerald" />
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <div className="fx-card">
            <h2 className="mb-4 text-base font-semibold">Customer Risk Tier Distribution</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.risk_tier_distribution || []}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="tier" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#f59e0b" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="fx-card">
            <h2 className="mb-4 text-base font-semibold">Alerts by Severity</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.alert_severity_breakdown || []}
                    dataKey="count"
                    nameKey="severity"
                    cx="50%"
                    cy="50%"
                    outerRadius={95}
                    label
                  >
                    {(data.alert_severity_breakdown || []).map((_: any, i: number) => (
                      <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (user?.role === "BRANCH_MANAGER") {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold">Branch Manager Performance Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Regional deposit volumes, branch targets, and staff headcount.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <StatCard title="Managed Branches" value={data.total_branches} icon={Building2} accent="blue" />
          <StatCard title="Active Employees" value={data.total_employees} icon={Users} accent="indigo" />
          <StatCard title="Total Managed Deposits" value={`$${data.total_deposits_managed}`} icon={Landmark} accent="emerald" />
        </div>

        <div className="fx-card">
          <h2 className="mb-4 text-base font-semibold">Branch Deposits vs Monthly Target</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.branches || []}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="code" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="total_deposits" name="Deposits ($)" fill="#10b981" radius={[6, 6, 0, 0]} />
                <Bar dataKey="monthly_target" name="Target ($)" fill="#2563eb" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    );
  }

  if (user?.role === "EMPLOYEE") {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold">Bank Operations & Employee Workspace</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Daily operational queue for KYC verifications, loan underwriting, and customer support.
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <StatCard title="Pending KYC Reviews" value={data.pending_kyc_count} icon={ShieldCheck} accent="amber" />
          <StatCard title="Pending Loan Applications" value={data.pending_loan_applications} icon={Wallet} accent="blue" />
          <StatCard title="Open Support Tickets" value={data.open_support_tickets} icon={Activity} accent="rose" />
          <StatCard title="Today's Transactions" value={data.today_transactions_count} icon={TrendingUp} accent="emerald" />
          <StatCard title="Total Customers" value={data.total_customers} icon={Users} accent="indigo" />
          <StatCard title="Active Accounts" value={data.active_accounts} icon={Landmark} accent="blue" />
        </div>
      </div>
    );
  }

  // CUSTOMER DASHBOARD
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Welcome back, {user?.first_name}</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Customer #{data.customer_number} · Segment: {data.segment_label}
          </p>
        </div>
        <StatusBadge value={data.kyc_status || "PENDING"} />
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Total Liquidity"
          value={`$${data.total_balance}`}
          subtitle={`${data.accounts_count} linked accounts`}
          icon={Landmark}
          accent="emerald"
        />
        <StatCard
          title="Loan Outstanding"
          value={`$${data.loan_outstanding}`}
          subtitle={`${data.active_loans_count} active loans`}
          icon={Wallet}
          accent="blue"
        />
        <StatCard
          title="AI Credit Score"
          value={data.credit_score || "N/A"}
          subtitle={data.credit_band ? `Band: ${data.credit_band}` : "Run AI assessment"}
          icon={TrendingUp}
          accent="indigo"
        />
        <StatCard
          title="Cards & Alerts"
          value={`${data.cards_count} Cards`}
          subtitle={`${data.unread_notifications} unread notifications`}
          icon={CreditCard}
          accent="amber"
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="fx-card">
          <h2 className="mb-4 text-base font-semibold">30-Day Cash Flow Activity</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.daily_flow || []}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="amount" fill="#2563eb" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="fx-card">
          <h2 className="mb-4 text-base font-semibold">Spending by Category</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.spend_by_category || []}
                  dataKey="total"
                  nameKey="category"
                  cx="50%"
                  cy="50%"
                  outerRadius={95}
                  label
                >
                  {(data.spend_by_category || []).map((_: any, i: number) => (
                    <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
