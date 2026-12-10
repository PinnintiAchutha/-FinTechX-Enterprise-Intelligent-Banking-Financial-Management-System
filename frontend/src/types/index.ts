export type UserRole =
  | "CUSTOMER"
  | "EMPLOYEE"
  | "BRANCH_MANAGER"
  | "RISK_ANALYST"
  | "ADMIN";

export interface User {
  id: string;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone_number: string;
  role: UserRole;
  is_active: boolean;
  is_email_verified: boolean;
  mfa_enabled: boolean;
  preferred_theme: "dark" | "light";
  created_at: string;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface BankAccount {
  id: string;
  customer: string;
  customer_name: string;
  customer_number: string;
  branch_name: string | null;
  account_number: string;
  account_type: "SAVINGS" | "CURRENT" | "FIXED_DEPOSIT" | "RECURRING_DEPOSIT";
  nickname: string;
  currency: string;
  balance: string;
  available_balance: string;
  overdraft_limit: string;
  interest_rate: string;
  daily_transfer_limit: string;
  status: "ACTIVE" | "FROZEN" | "CLOSED";
  frozen_reason: string;
  created_at: string;
  fixed_deposit_detail?: {
    principal_amount: string;
    tenure_months: number;
    annual_interest_rate: string;
    maturity_date: string;
    maturity_amount: string;
    auto_renew: boolean;
  };
  recurring_deposit_detail?: {
    monthly_installment: string;
    tenure_months: number;
    installments_paid: number;
    annual_interest_rate: string;
    next_due_date: string;
    maturity_amount: string;
  };
}

export interface Transaction {
  id: string;
  reference: string;
  account: string;
  account_number: string;
  counterparty_number: string | null;
  transaction_type: string;
  amount: string;
  balance_after: string;
  status: string;
  description: string;
  risk_score: string;
  is_flagged: boolean;
  created_at: string;
}

export interface Beneficiary {
  id: string;
  nickname: string;
  account_number: string;
  bank_name: string;
  ifsc_or_routing: string;
  is_internal: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface ScheduledTransfer {
  id: string;
  source_account: string;
  source_account_number: string;
  destination_account_number: string;
  amount: string;
  frequency: "ONCE" | "WEEKLY" | "MONTHLY";
  next_run_at: string;
  description: string;
  status: "ACTIVE" | "PAUSED" | "COMPLETED" | "FAILED";
  executions_count: number;
}

export interface LoanProduct {
  id: string;
  code: string;
  name: string;
  min_amount: string;
  max_amount: string;
  min_tenure_months: number;
  max_tenure_months: number;
  annual_interest_rate: string;
  description: string;
}

export interface LoanApplication {
  id: string;
  application_number: string;
  customer_name: string;
  product: string;
  product_name: string;
  disbursement_account: string;
  requested_amount: string;
  tenure_months: number;
  purpose: string;
  annual_income_declared: string;
  ml_eligibility_score: string;
  ml_recommended_decision: string;
  status: "PENDING" | "APPROVED" | "REJECTED" | "DISBURSED";
  review_notes: string;
  created_at: string;
}

export interface EMIScheduleItem {
  id: string;
  installment_number: number;
  due_date: string;
  principal_component: string;
  interest_component: string;
  total_emi: string;
  penalty_amount: string;
  remaining_balance: string;
  status: "UPCOMING" | "PAID" | "OVERDUE";
  paid_at: string | null;
}

export interface Loan {
  id: string;
  loan_number: string;
  customer_name: string;
  product_name: string;
  principal_amount: string;
  annual_interest_rate: string;
  tenure_months: number;
  emi_amount: string;
  outstanding_principal: string;
  total_interest_payable: string;
  status: "ACTIVE" | "PAID_OFF" | "DEFAULTED";
  next_due_date: string | null;
  emi_schedule: EMIScheduleItem[];
}

export interface Card {
  id: string;
  account: string;
  account_number: string;
  card_token: string;
  card_last4: string;
  card_number_masked: string;
  card_type: "DEBIT" | "CREDIT";
  network: "VISA" | "MASTERCARD";
  cardholder_name: string;
  expiry_month: number;
  expiry_year: number;
  status: "ACTIVE" | "FROZEN" | "BLOCKED";
  daily_limit: string;
  credit_limit: string;
  outstanding_credit_balance: string;
  online_payments_enabled: boolean;
  international_enabled: boolean;
  atm_enabled: boolean;
}

export interface PaymentGatewayTx {
  id: string;
  payment_reference: string;
  account_number: string;
  merchant_name: string;
  merchant_category: string;
  amount: string;
  refunded_amount: string;
  gateway_provider: string;
  status: string;
  created_at: string;
}

export interface BudgetSummaryItem {
  id: string;
  category: string;
  limit_amount: string;
  spent_amount: string;
  remaining_amount: string;
  utilization_percent: number;
  status: "ON_TRACK" | "WARNING" | "EXCEEDED";
}

export interface Expense {
  id: string;
  category: string;
  merchant: string;
  amount: string;
  expense_date: string;
  description: string;
  account_number: string;
}

export interface FraudAlert {
  id: string;
  alert_reference: string;
  customer_name: string;
  account_number: string;
  amount: string;
  risk_score: string;
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  status: "OPEN" | "UNDER_INVESTIGATION" | "FALSE_POSITIVE" | "CONFIRMED_FRAUD";
  reasons: string[];
  resolution_notes: string;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}

export interface SupportTicket {
  id: string;
  ticket_number: string;
  user_email: string;
  subject: string;
  category: string;
  priority: string;
  status: "OPEN" | "IN_PROGRESS" | "RESOLVED" | "CLOSED";
  description: string;
  resolution_notes: string;
  messages: {
    id: string;
    sender_email: string;
    sender_role: string;
    body: string;
    created_at: string;
  }[];
  created_at: string;
}

export interface KYCDocument {
  id: string;
  customer: string;
  document_type: string;
  masked_document_number: string;
  issuing_country: string;
  verification_status: string;
  simulated_match_score: string;
  reviewer_notes: string;
  created_at: string;
}

export interface Branch {
  id: string;
  code: string;
  name: string;
  city: string;
  state: string;
  ifsc_or_routing: string;
  manager_email: string | null;
  employee_count: number;
  customer_count: number;
  monthly_target_volume: string;
  is_active: boolean;
}
