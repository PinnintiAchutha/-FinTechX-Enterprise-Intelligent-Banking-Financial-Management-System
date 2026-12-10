import { apiClient } from "./client";
import type {
  AuthTokens,
  BankAccount,
  Beneficiary,
  Branch,
  Card,
  Expense,
  FraudAlert,
  KYCDocument,
  Loan,
  LoanApplication,
  LoanProduct,
  NotificationItem,
  PaginatedResponse,
  PaymentGatewayTx,
  ScheduledTransfer,
  SupportTicket,
  Transaction,
  User,
} from "../types";

export const authApi = {
  login: (payload: { email: string; password: string; mfa_code?: string }) =>
    apiClient.post<{ user?: User; tokens?: AuthTokens; mfa_required?: boolean; simulated_otp_preview?: string }>("/auth/login/", payload),
  register: (payload: {
    email: string;
    username: string;
    password: string;
    first_name: string;
    last_name: string;
    phone_number?: string;
  }) => apiClient.post<{ user: User; tokens: AuthTokens }>("/auth/register/", payload),
  me: () => apiClient.get<User>("/auth/me/"),
  updateMe: (payload: Partial<User>) => apiClient.patch<User>("/auth/me/", payload),
  changePassword: (payload: { current_password: string; new_password: string }) =>
    apiClient.post("/auth/change-password/", payload),
  logout: (refresh: string | null) => apiClient.post("/auth/logout/", { refresh }),
  listUsers: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<User>>("/auth/users/", { params }),
  updateUserRole: (id: string, payload: { role?: string; is_active?: boolean }) =>
    apiClient.patch<User>(`/auth/users/${id}/`, payload),
};

export const analyticsApi = {
  dashboard: () => apiClient.get<Record<string, unknown>>("/analytics/dashboard/"),
};

export const bankingApi = {
  listAccounts: (params?: Record<string, string | number>) =>
    apiClient.get<PaginatedResponse<BankAccount>>("/banking/accounts/", { params }),
  openAccount: (payload: { account_type: string; initial_deposit: string; nickname: string }) =>
    apiClient.post<BankAccount>("/banking/accounts/", payload),
  deposit: (id: string, payload: { amount: string; description: string }) =>
    apiClient.post(`/banking/accounts/${id}/deposit/`, payload),
  withdraw: (id: string, payload: { amount: string; description: string }) =>
    apiClient.post(`/banking/accounts/${id}/withdraw/`, payload),
  openFD: (payload: { source_account_id: string; principal_amount: string; tenure_months: number; auto_renew: boolean }) =>
    apiClient.post<BankAccount>("/banking/accounts/open-fixed-deposit/", payload),
  openRD: (payload: { source_account_id: string; monthly_installment: string; tenure_months: number }) =>
    apiClient.post<BankAccount>("/banking/accounts/open-recurring-deposit/", payload),
  freezeAccount: (id: string, reason: string) =>
    apiClient.post(`/banking/accounts/${id}/freeze/`, { reason }),
  unfreezeAccount: (id: string) =>
    apiClient.post(`/banking/accounts/${id}/unfreeze/`),
  generateStatement: (id: string, payload: { period_start?: string; period_end?: string }) =>
    apiClient.post(`/banking/accounts/${id}/generate-statement/`, payload),
  listStatements: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/banking/statements/"),
};

export const transfersApi = {
  executeTransfer: (payload: {
    source_account_id: string;
    destination_account_number: string;
    amount: string;
    description: string;
    idempotency_key: string;
    channel: string;
  }) => apiClient.post("/transfers/execute/", payload),
  listTransactions: (params?: Record<string, string | number>) =>
    apiClient.get<PaginatedResponse<Transaction>>("/transfers/transactions/", { params }),
  listBeneficiaries: () =>
    apiClient.get<PaginatedResponse<Beneficiary>>("/transfers/beneficiaries/"),
  addBeneficiary: (payload: {
    nickname: string;
    account_number: string;
    bank_name: string;
    ifsc_or_routing: string;
  }) => apiClient.post<Beneficiary>("/transfers/beneficiaries/", payload),
  deleteBeneficiary: (id: string) => apiClient.delete(`/transfers/beneficiaries/${id}/`),
  listScheduled: () =>
    apiClient.get<PaginatedResponse<ScheduledTransfer>>("/transfers/scheduled/"),
  createScheduled: (payload: {
    source_account: string;
    destination_account_number: string;
    amount: string;
    frequency: string;
    next_run_at: string;
    description: string;
  }) => apiClient.post<ScheduledTransfer>("/transfers/scheduled/", payload),
  toggleScheduledPause: (id: string) =>
    apiClient.post<ScheduledTransfer>(`/transfers/scheduled/${id}/toggle-pause/`),
};

export const loansApi = {
  calculateEMI: (payload: { principal: string; annual_interest_rate: string; tenure_months: number }) =>
    apiClient.post("/loans/emi-calculator/", payload),
  listProducts: () => apiClient.get<PaginatedResponse<LoanProduct>>("/loans/products/"),
  listApplications: () => apiClient.get<PaginatedResponse<LoanApplication>>("/loans/applications/"),
  apply: (payload: {
    product: string;
    disbursement_account: string;
    requested_amount: string;
    tenure_months: number;
    purpose: string;
    annual_income_declared: string;
    existing_monthly_debt: string;
  }) => apiClient.post<LoanApplication>("/loans/applications/", payload),
  decideApplication: (id: string, decision: "APPROVE" | "REJECT", notes: string) =>
    apiClient.post(`/loans/applications/${id}/decide/`, { decision, notes }),
  listLoans: () => apiClient.get<PaginatedResponse<Loan>>("/loans/active/"),
  payEMI: (loanId: string, source_account_id?: string) =>
    apiClient.post(`/loans/active/${loanId}/pay-emi/`, { source_account_id }),
};

export const cardsApi = {
  listCards: () => apiClient.get<PaginatedResponse<Card>>("/cards/"),
  issueCard: (payload: {
    account_id: string;
    card_type: "DEBIT" | "CREDIT";
    network: "VISA" | "MASTERCARD";
    pin: string;
    daily_limit: string;
    credit_limit?: string;
  }) => apiClient.post<Card>("/cards/", payload),
  freeze: (id: string) => apiClient.post<Card>(`/cards/${id}/freeze/`),
  unfreeze: (id: string) => apiClient.post<Card>(`/cards/${id}/unfreeze/`),
  block: (id: string) => apiClient.post<Card>(`/cards/${id}/block/`),
  charge: (id: string, payload: { amount: string; merchant_name: string; category: string }) =>
    apiClient.post(`/cards/${id}/charge/`, payload),
  repay: (id: string, amount: string) => apiClient.post<Card>(`/cards/${id}/repay/`, { amount }),
};

export const paymentsApi = {
  listPayments: () => apiClient.get<PaginatedResponse<PaymentGatewayTx>>("/payments/gateway/"),
  createPayment: (payload: {
    account_id: string;
    merchant_name: string;
    merchant_category: string;
    amount: string;
    gateway_provider: string;
    idempotency_key: string;
  }) => apiClient.post<PaymentGatewayTx>("/payments/gateway/", payload),
  refundPayment: (id: string, payload: { amount: string; reason: string }) =>
    apiClient.post(`/payments/gateway/${id}/refund/`, payload),
  listRefunds: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/payments/refunds/"),
};

export const financeApi = {
  listBudgets: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/finance/budgets/"),
  createBudget: (payload: {
    category: string;
    month: number;
    year: number;
    limit_amount: string;
    alert_threshold_percent: number;
  }) => apiClient.post("/finance/budgets/", payload),
  budgetSummary: () => apiClient.get("/finance/budgets/summary/"),
  listExpenses: (params?: Record<string, string | number>) =>
    apiClient.get<PaginatedResponse<Expense>>("/finance/expenses/", { params }),
  recordExpense: (payload: {
    account?: string;
    category: string;
    merchant: string;
    amount: string;
    expense_date?: string;
    description?: string;
  }) => apiClient.post<Expense>("/finance/expenses/", payload),
  categoryBreakdown: () => apiClient.get<{ category: string; total: string }[]>("/finance/expenses/category-breakdown/"),
};

export const riskApi = {
  mlInsights: () => apiClient.get("/risk/ml-insights/"),
  listFraudAlerts: () => apiClient.get<PaginatedResponse<FraudAlert>>("/risk/fraud-alerts/"),
  resolveFraudAlert: (id: string, status: string, notes: string) =>
    apiClient.post(`/risk/fraud-alerts/${id}/resolve/`, { status, notes }),
  predictCreditScore: (customer_id?: string) =>
    apiClient.post("/risk/credit-scores/predict/", customer_id ? { customer_id } : {}),
  runAssessment: (customer_id?: string) =>
    apiClient.post("/risk/assessments/run/", customer_id ? { customer_id } : {}),
  listCompliance: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/risk/compliance/"),
  generateCompliance: (report_type = "AML_SUMMARY") =>
    apiClient.post("/risk/compliance/generate/", { report_type }),
};

export const operationsApi = {
  listNotifications: () =>
    apiClient.get<PaginatedResponse<NotificationItem>>("/operations/notifications/"),
  markRead: (id: string) => apiClient.post(`/operations/notifications/${id}/mark-read/`),
  markAllRead: () => apiClient.post("/operations/notifications/mark-all-read/"),
  listTickets: () =>
    apiClient.get<PaginatedResponse<SupportTicket>>("/operations/support-tickets/"),
  createTicket: (payload: { subject: string; description: string; category: string; priority: string }) =>
    apiClient.post<SupportTicket>("/operations/support-tickets/", payload),
  replyTicket: (id: string, body: string) =>
    apiClient.post<SupportTicket>(`/operations/support-tickets/${id}/reply/`, { body }),
  resolveTicket: (id: string, resolution_notes: string) =>
    apiClient.post<SupportTicket>(`/operations/support-tickets/${id}/resolve/`, { resolution_notes }),
  listAuditLogs: (params?: Record<string, string | number>) =>
    apiClient.get<PaginatedResponse<Record<string, unknown>>>("/operations/audit-logs/", { params }),
};

export const customersApi = {
  myProfile: () => apiClient.get("/customers/profiles/me/"),
  listCustomers: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/customers/profiles/"),
  listKYC: () => apiClient.get<PaginatedResponse<KYCDocument>>("/customers/kyc/"),
  submitKYC: (payload: { document_type: string; document_number: string; issuing_country: string }) =>
    apiClient.post<KYCDocument>("/customers/kyc/", payload),
  reviewKYC: (id: string, decision: "VERIFIED" | "REJECTED", notes: string) =>
    apiClient.post(`/customers/kyc/${id}/review/`, { decision, notes }),
};

export const orgApi = {
  listBranches: () => apiClient.get<PaginatedResponse<Branch>>("/organization/branches/"),
  createBranch: (payload: Record<string, unknown>) =>
    apiClient.post<Branch>("/organization/branches/", payload),
  listEmployees: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/organization/employees/"),
};

export const ledgerApi = {
  listAccounts: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/ledger/accounts/"),
  listJournals: () => apiClient.get<PaginatedResponse<Record<string, unknown>>>("/ledger/journals/"),
  listReconciliations: () =>
    apiClient.get<PaginatedResponse<Record<string, unknown>>>("/ledger/reconciliations/"),
  runReconciliation: (notes = "Manual dashboard trigger") =>
    apiClient.post("/ledger/reconciliations/run/", { notes }),
};
