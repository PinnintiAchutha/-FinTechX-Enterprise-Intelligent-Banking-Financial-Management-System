import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";
import { AccountsPage } from "./pages/AccountsPage";
import { BeneficiariesPage } from "./pages/BeneficiariesPage";
import { BudgetsExpensesPage } from "./pages/BudgetsExpensesPage";
import { CardsPage } from "./pages/CardsPage";
import { CreditInsightsPage } from "./pages/CreditInsightsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { LoansPage } from "./pages/LoansPage";
import { LoginPage } from "./pages/LoginPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { PaymentsRefundsPage } from "./pages/PaymentsRefundsPage";
import { ProfilePage } from "./pages/ProfilePage";
import { RegisterPage } from "./pages/RegisterPage";
import {
  FraudCompliancePage,
  KYCReviewPage,
  LedgerReconciliationPage,
  OrganizationPage,
} from "./pages/StaffOperationsPages";
import { StatementsPage } from "./pages/StatementsPage";
import { SupportPage } from "./pages/SupportPage";
import { TransfersPage } from "./pages/TransfersPage";

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center text-sm text-slate-500">
        Loading FinTechX...
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

export const AppRoutes: React.FC = () => (
  <Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route
      path="/"
      element={
        <ProtectedRoute>
          <Layout />
        </ProtectedRoute>
      }
    >
      <Route index element={<DashboardPage />} />
      <Route path="accounts" element={<AccountsPage />} />
      <Route path="transfers" element={<TransfersPage />} />
      <Route path="beneficiaries" element={<BeneficiariesPage />} />
      <Route path="loans" element={<LoansPage />} />
      <Route path="cards" element={<CardsPage />} />
      <Route path="payments" element={<PaymentsRefundsPage />} />
      <Route path="finance" element={<BudgetsExpensesPage />} />
      <Route path="ai-insights" element={<CreditInsightsPage />} />
      <Route path="statements" element={<StatementsPage />} />
      <Route path="notifications" element={<NotificationsPage />} />
      <Route path="support" element={<SupportPage />} />
      <Route path="profile" element={<ProfilePage />} />
      <Route path="staff/kyc" element={<KYCReviewPage />} />
      <Route path="staff/risk" element={<FraudCompliancePage />} />
      <Route path="staff/ledger" element={<LedgerReconciliationPage />} />
      <Route path="staff/organization" element={<OrganizationPage />} />
    </Route>
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes>
);

export const App: React.FC = () => (
  <ThemeProvider>
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  </ThemeProvider>
);

export default App;
