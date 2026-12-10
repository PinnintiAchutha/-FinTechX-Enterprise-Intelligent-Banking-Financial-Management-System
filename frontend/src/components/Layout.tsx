import React, { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  ArrowLeftRight,
  Bell,
  BookOpen,
  Building2,
  CreditCard,
  FileText,
  HelpCircle,
  Landmark,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PieChart,
  ShieldAlert,
  Sparkles,
  Sun,
  UserCheck,
  UserCircle,
  Users,
  Wallet,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";
import type { UserRole } from "../types";

interface NavItem {
  to: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  roles?: UserRole[];
}

const NAV_ITEMS: NavItem[] = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/accounts", label: "Accounts & Deposits", icon: Landmark },
  { to: "/transfers", label: "Transfers & History", icon: ArrowLeftRight },
  { to: "/beneficiaries", label: "Beneficiaries", icon: Users },
  { to: "/loans", label: "Loans & EMI Calc", icon: Wallet },
  { to: "/cards", label: "Cards", icon: CreditCard },
  { to: "/payments", label: "Payments & Refunds", icon: Activity },
  { to: "/finance", label: "Budgets & Expenses", icon: PieChart },
  { to: "/ai-insights", label: "AI Credit & Insights", icon: Sparkles },
  { to: "/statements", label: "Statements", icon: FileText },
  {
    to: "/staff/kyc",
    label: "KYC Review",
    icon: UserCheck,
    roles: ["EMPLOYEE", "BRANCH_MANAGER", "RISK_ANALYST", "ADMIN"],
  },
  {
    to: "/staff/risk",
    label: "Fraud & Compliance",
    icon: ShieldAlert,
    roles: ["RISK_ANALYST", "BRANCH_MANAGER", "EMPLOYEE", "ADMIN"],
  },
  {
    to: "/staff/ledger",
    label: "Ledger & Reconcile",
    icon: BookOpen,
    roles: ["EMPLOYEE", "BRANCH_MANAGER", "ADMIN"],
  },
  {
    to: "/staff/organization",
    label: "Branches & Staff",
    icon: Building2,
    roles: ["BRANCH_MANAGER", "EMPLOYEE", "ADMIN"],
  },
  { to: "/notifications", label: "Notifications", icon: Bell },
  { to: "/support", label: "Support Center", icon: HelpCircle },
  { to: "/profile", label: "Profile & Security", icon: UserCircle },
];

export const Layout: React.FC = () => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const visibleNav = NAV_ITEMS.filter(
    (item) => !item.roles || (user && item.roles.includes(user.role))
  );

  return (
    <div className="flex min-h-screen bg-slate-50 dark:bg-slate-950">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform dark:border-slate-800 dark:bg-slate-900 lg:static lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-200 px-5 dark:border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600 font-bold text-white">
              FX
            </div>
            <div>
              <span className="text-base font-bold tracking-tight text-slate-900 dark:text-white">
                FinTechX
              </span>
              <p className="text-[10px] uppercase tracking-widest text-blue-600 dark:text-blue-400">
                Enterprise Core
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="rounded-lg p-1 text-slate-500 lg:hidden"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {visibleNav.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                    isActive
                      ? "bg-blue-600 text-white shadow-sm"
                      : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 p-4 dark:border-slate-800">
          <div className="mb-3 rounded-lg bg-slate-100 p-2.5 dark:bg-slate-800">
            <p className="truncate text-xs font-semibold text-slate-900 dark:text-white">
              {user?.full_name}
            </p>
            <p className="truncate text-[11px] text-slate-500 dark:text-slate-400">
              {user?.role.replace(/_/g, " ")}
            </p>
          </div>
          <button
            type="button"
            onClick={logout}
            className="fx-btn-secondary w-full justify-center text-xs"
          >
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex flex-1 flex-col min-w-0">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-200 bg-white/80 px-4 backdrop-blur dark:border-slate-800 dark:bg-slate-900/80 lg:px-8">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800 lg:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="rounded-full bg-amber-500/15 px-3 py-1 text-xs font-medium text-amber-600 dark:text-amber-400">
              Simulated Banking Environment
            </span>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="rounded-lg border border-slate-200 p-2 text-slate-600 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
