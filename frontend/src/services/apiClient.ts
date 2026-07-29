import { environment } from "../config/environment";
import type {
  Account,
  AuthResponse,
  Budget,
  BudgetCreatePayload,
  Category,
  CategoryCreatePayload,
  ChatMessage,
  ChatResponse,
  ChatSession,
  FinancialSummaryReport,
  Goal,
  GoalCreatePayload,
  GoalProgressReport,
  MonthlyReport,
  SpendingTrendReport,
  Transaction,
  TransactionCreatePayload,
  TransactionUpdatePayload,
  TransactionType,
  User
} from "../types/api";

export type HealthResponse = {
  service: string;
  environment: string;
  status: "ok";
};

export type DatabaseHealthResponse = {
  service: string;
  status: "ok" | "unhealthy";
  database: "available" | "unavailable";
  detail?: string;
};

type RequestOptions = {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  token?: string | null;
  body?: unknown;
  query?: Record<string, string | number | boolean | null | undefined>;
};

type StreamHandlers = {
  onSession?: (sessionId: string) => void;
  onToolCall?: (toolCall: Record<string, unknown>) => void;
  onMessage?: (content: string) => void;
  onError?: (message: string) => void;
  onDone?: () => void;
};

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const url = buildUrl(path, options.query);
  const headers: Record<string, string> = { Accept: "application/json" };

  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  if (options.token) {
    headers.Authorization = `Bearer ${options.token}`;
  }

  const response = await fetch(url, {
    method: options.method ?? "GET",
    headers,
    body: options.body === undefined ? undefined : JSON.stringify(options.body)
  });

  const payload = await readJson(response);
  if (!response.ok) {
    throw new ApiError(resolveErrorMessage(payload, response.status), response.status);
  }

  return payload as T;
}

function buildUrl(path: string, query?: RequestOptions["query"]): string {
  const url = new URL(`${environment.apiBaseUrl}${path}`);
  Object.entries(query ?? {}).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== "") {
      url.searchParams.set(key, String(value));
    }
  });
  return url.toString();
}

async function readJson(response: Response): Promise<unknown> {
  const text = await response.text();
  if (!text) {
    return {};
  }

  try {
    return JSON.parse(text) as unknown;
  } catch {
    return { message: text };
  }
}

function resolveErrorMessage(payload: unknown, status: number): string {
  if (isRecord(payload)) {
    const error = payload.error;
    if (isRecord(error) && typeof error.message === "string") {
      return error.message;
    }
    if (typeof payload.message === "string") {
      return payload.message;
    }
  }
  return `Request failed with status ${status}`;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/health");
}

export function getDatabaseHealth(): Promise<DatabaseHealthResponse> {
  return request<DatabaseHealthResponse>("/health/database");
}

export const authApi = {
  login(email: string, password: string): Promise<AuthResponse> {
    return request<AuthResponse>("/auth/login", {
      method: "POST",
      body: { email, password }
    });
  },

  register(payload: {
    email: string;
    password: string;
    first_name: string;
    last_name: string;
  }): Promise<AuthResponse> {
    return request<AuthResponse>("/auth/register", {
      method: "POST",
      body: payload
    });
  },

  getProfile(token: string): Promise<{ user: User }> {
    return request<{ user: User }>("/auth/me", { token });
  }
};

export const financeApi = {
  listAccounts(token: string) {
    return request<{ accounts: Account[]; pagination: { total: number } }>("/accounts", {
      token,
      query: { limit: 100 }
    });
  },

  listTransactions(token: string, query: Record<string, string | number | undefined> = {}) {
    return request<{ transactions: Transaction[]; pagination: { total: number } }>("/transactions", {
      token,
      query: { limit: 50, ...query }
    });
  },

  createTransaction(token: string, payload: TransactionCreatePayload) {
    return request<{ transaction: Transaction }>("/transactions", {
      method: "POST",
      token,
      body: payload
    });
  },

  updateTransaction(token: string, transactionId: string, payload: TransactionUpdatePayload) {
    return request<{ transaction: Transaction }>(`/transactions/${transactionId}`, {
      method: "PATCH",
      token,
      body: payload
    });
  },

  deleteTransaction(token: string, transactionId: string) {
    return request<{ message: string }>(`/transactions/${transactionId}`, {
      method: "DELETE",
      token
    });
  },

  listCategories(token: string, type?: TransactionType) {
    return request<{ categories: Category[]; pagination: { total: number } }>("/categories", {
      token,
      query: { limit: 100, type }
    });
  },

  createCategory(token: string, payload: CategoryCreatePayload) {
    return request<{ category: Category }>("/categories", {
      method: "POST",
      token,
      body: payload
    });
  },

  deactivateCategory(token: string, categoryId: string) {
    return request<{ category: Category }>(`/categories/${categoryId}`, {
      method: "DELETE",
      token
    });
  },

  listBudgets(token: string) {
    return request<{ budgets: Budget[]; pagination: { total: number } }>("/budgets", {
      token,
      query: { limit: 100 }
    });
  },

  createBudget(token: string, payload: BudgetCreatePayload) {
    return request<{ budget: Budget }>("/budgets", {
      method: "POST",
      token,
      body: payload
    });
  },

  deactivateBudget(token: string, budgetId: string) {
    return request<{ budget: Budget }>(`/budgets/${budgetId}`, {
      method: "DELETE",
      token
    });
  },

  listGoals(token: string) {
    return request<{ goals: Goal[]; pagination: { total: number } }>("/goals", {
      token,
      query: { limit: 100 }
    });
  },

  createGoal(token: string, payload: GoalCreatePayload) {
    return request<{ goal: Goal }>("/goals", {
      method: "POST",
      token,
      body: payload
    });
  },

  cancelGoal(token: string, goalId: string) {
    return request<{ goal: Goal }>(`/goals/${goalId}`, {
      method: "DELETE",
      token
    });
  }
};

export const reportApi = {
  getSummary(token: string) {
    return request<{ report: FinancialSummaryReport }>("/reports/summary", { token });
  },

  getMonthly(token: string, year: number, month: number) {
    return request<{ report: MonthlyReport }>("/reports/monthly", {
      token,
      query: { year, month }
    });
  },

  getCategoryReport(token: string, type: TransactionType = "expense") {
    return request<{ report: { categories: MonthlyReport["category_breakdown"] } }>("/reports/categories", {
      token,
      query: { type }
    });
  },

  getBudgetPerformance(token: string, year: number, month: number) {
    return request<{ report: { budgets: MonthlyReport["budget_performance"] } }>("/reports/budgets", {
      token,
      query: { year, month }
    });
  },

  getGoalProgress(token: string) {
    return request<{ report: GoalProgressReport }>("/reports/goals", { token });
  },

  getTrends(token: string, months = 6) {
    const today = new Date();
    return request<{ report: SpendingTrendReport }>("/reports/trends", {
      token,
      query: { months, end_year: today.getFullYear(), end_month: today.getMonth() + 1 }
    });
  }
};

export const aiApi = {
  chat(token: string, message: string, sessionId?: string | null) {
    return request<{ chat: ChatResponse }>("/ai/chat", {
      method: "POST",
      token,
      body: { message, session_id: sessionId ?? null }
    });
  },

  getHistory(token: string, sessionId: string) {
    return request<{ messages: ChatMessage[]; pagination: { total: number } }>("/ai/history", {
      token,
      query: { session_id: sessionId }
    });
  },

  getSessions(token: string) {
    return request<{ sessions: ChatSession[] }>("/ai/sessions", { token });
  },

  async streamChat(
    token: string,
    message: string,
    sessionId: string | null,
    handlers: StreamHandlers
  ): Promise<void> {
    const response = await fetch(environment.sseUrl, {
      method: "POST",
      headers: {
        Accept: "text/event-stream",
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ message, session_id: sessionId })
    });

    if (!response.ok) {
      const payload = await readJson(response);
      throw new ApiError(resolveErrorMessage(payload, response.status), response.status);
    }

    if (!response.body) {
      throw new ApiError("Streaming response is not available.", response.status);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) {
        break;
      }
      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split("\n\n");
      buffer = blocks.pop() ?? "";
      blocks.forEach((block) => dispatchStreamEvent(block, handlers));
    }

    if (buffer.trim()) {
      dispatchStreamEvent(buffer, handlers);
    }
  }
};

function dispatchStreamEvent(block: string, handlers: StreamHandlers): void {
  const lines = block.split(/\r?\n/);
  const event = lines.find((line) => line.startsWith("event:"))?.replace("event:", "").trim();
  const dataLine = lines.find((line) => line.startsWith("data:"))?.replace("data:", "").trim();
  const payload = dataLine ? (JSON.parse(dataLine) as Record<string, unknown>) : {};

  if (event === "session" && typeof payload.session_id === "string") {
    handlers.onSession?.(payload.session_id);
    return;
  }
  if (event === "tool_call") {
    handlers.onToolCall?.(payload);
    return;
  }
  if (event === "message" && typeof payload.content === "string") {
    handlers.onMessage?.(payload.content);
    return;
  }
  if (event === "error") {
    const message = typeof payload.message === "string" ? payload.message : "The assistant stream failed.";
    handlers.onError?.(message);
    return;
  }
  if (event === "done") {
    handlers.onDone?.();
  }
}
