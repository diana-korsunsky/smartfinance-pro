export type Money = string;

export type Pagination = {
  limit: number;
  offset: number;
  total: number;
};

export type User = {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type AuthTokens = {
  access_token: string;
  refresh_token: string;
  token_type: string;
};

export type AuthResponse = {
  user: User;
  tokens: AuthTokens;
};

export type TransactionType = "income" | "expense";

export type Account = {
  id: string;
  user_id: string;
  name: string;
  account_type: string;
  currency: string;
  initial_balance: Money;
  current_balance: Money;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type Category = {
  id: string;
  user_id: string;
  parent_id: string | null;
  name: string;
  category_type: TransactionType;
  color: string;
  icon: string;
  is_system: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type Transaction = {
  id: string;
  user_id: string;
  account_id: string;
  category_id: string | null;
  transaction_type: TransactionType;
  amount: Money;
  currency: string;
  occurred_at: string;
  description: string;
  merchant: string | null;
  notes: string | null;
  external_id: string | null;
  created_at: string;
  updated_at: string;
};

export type Budget = {
  id: string;
  user_id: string;
  category_id: string | null;
  name: string;
  amount: Money;
  currency: string;
  period: "monthly" | "weekly" | "yearly";
  start_date: string;
  end_date: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type Goal = {
  id: string;
  user_id: string;
  name: string;
  target_amount: Money;
  current_amount: Money;
  currency: string;
  target_date: string | null;
  priority: "low" | "medium" | "high";
  status: "active" | "completed" | "cancelled";
  description: string | null;
  created_at: string;
  updated_at: string;
};

export type TransactionCreatePayload = {
  account_id: string;
  category_id?: string | null;
  transaction_type: TransactionType;
  amount: Money;
  currency: string;
  occurred_at?: string;
  description: string;
  merchant?: string | null;
  notes?: string | null;
};

export type TransactionUpdatePayload = Partial<TransactionCreatePayload>;

export type CategoryCreatePayload = {
  name: string;
  category_type: TransactionType;
  parent_id?: string | null;
  color: string;
  icon: string;
};

export type BudgetCreatePayload = {
  category_id?: string | null;
  name: string;
  amount: Money;
  currency: string;
  period: "monthly" | "weekly" | "yearly";
  start_date: string;
  end_date?: string | null;
};

export type GoalCreatePayload = {
  name: string;
  target_amount: Money;
  current_amount: Money;
  currency: string;
  target_date?: string | null;
  priority: "low" | "medium" | "high";
  status: "active" | "completed" | "cancelled";
  description?: string | null;
};

export type Totals = {
  income: Money;
  expense: Money;
  net_cash_flow: Money;
  savings_rate_percentage: Money;
  average_transaction: Money;
  transaction_count: number;
};

export type ReportPeriod = {
  start_date: string;
  end_date: string;
};

export type FinancialSummaryReport = {
  period: ReportPeriod;
  totals: Totals;
  account_balance: Money;
  active_budget_count: number;
  active_goal_count: number;
  generated_at: string;
};

export type CategoryBreakdown = {
  category_id: string | null;
  category_name: string;
  category_type: TransactionType;
  transaction_count: number;
  total_amount: Money;
  percentage: Money;
};

export type BudgetPerformance = {
  budget_id: string;
  budget_name: string;
  category_id: string | null;
  category_name: string | null;
  amount: Money;
  spent: Money;
  remaining: Money;
  utilization_percentage: Money;
  status: string;
};

export type TopExpense = {
  transaction_id: string;
  date: string;
  description: string;
  merchant: string | null;
  category_name: string | null;
  amount: Money;
};

export type MonthlyReport = {
  period: ReportPeriod;
  totals: Totals;
  category_breakdown: CategoryBreakdown[];
  budget_performance: BudgetPerformance[];
  top_expenses: TopExpense[];
  generated_at: string;
};

export type MonthlyTrend = {
  year: number;
  month: number;
  income: Money;
  expense: Money;
  net_cash_flow: Money;
  transaction_count: number;
};

export type SpendingTrendReport = {
  period: ReportPeriod;
  months: MonthlyTrend[];
  summary: {
    average_monthly_expense: Money;
    highest_expense_month: { year: number; month: number; expense: Money } | null;
    expense_change_percentage: Money;
  };
  generated_at: string;
};

export type GoalProgressReport = {
  goals: Array<{
    goal_id: string;
    name: string;
    target_amount: Money;
    current_amount: Money;
    remaining_amount: Money;
    progress_percentage: Money;
    priority: string;
    status: string;
    target_date: string | null;
  }>;
  summary: {
    total_goals: number;
    active_goals: number;
    completed_goals: number;
    total_target_amount: Money;
    total_current_amount: Money;
  };
  generated_at: string;
};

export type ChatResponse = {
  session_id: string;
  message: string;
  tool_calls: Array<Record<string, unknown>>;
};

export type ChatMessage = {
  id: string;
  session_id: string;
  message_role: "user" | "assistant" | "tool";
  content: string;
  tool_name: string | null;
  metadata_json: Record<string, unknown> | null;
  created_at: string | null;
};

export type ChatSession = {
  session_id: string;
  last_message_at: string | null;
  message_count: number;
};
