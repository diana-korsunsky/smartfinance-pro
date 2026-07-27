import { useEffect, useMemo, useState } from "react";

import { DataState } from "../components/DataState";
import { PageHeader } from "../components/PageHeader";
import { ProgressBar } from "../components/ProgressBar";
import { StatCard } from "../components/StatCard";
import { useAuth } from "../hooks/useAuth";
import { financeApi, reportApi } from "../services/apiClient";
import type { Budget, FinancialSummaryReport, Goal, SpendingTrendReport, Transaction } from "../types/api";
import { formatDate, formatMoney } from "../utils/formatters";

type DashboardState = {
  summary: FinancialSummaryReport | null;
  trends: SpendingTrendReport | null;
  transactions: Transaction[];
  budgets: Budget[];
  goals: Goal[];
};

const emptyDashboard: DashboardState = {
  summary: null,
  trends: null,
  transactions: [],
  budgets: [],
  goals: []
};

export function DashboardPage() {
  const { token } = useAuth();
  const [state, setState] = useState<DashboardState>(emptyDashboard);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      if (!token) {
        return;
      }
      setLoading(true);
      setError(null);
      try {
        const [summary, trends, transactions, budgets, goals] = await Promise.all([
          reportApi.getSummary(token),
          reportApi.getTrends(token, 6),
          financeApi.listTransactions(token, { limit: 6 }),
          financeApi.listBudgets(token),
          financeApi.listGoals(token)
        ]);
        if (!active) {
          return;
        }
        setState({
          summary: summary.report,
          trends: trends.report,
          transactions: transactions.transactions,
          budgets: budgets.budgets,
          goals: goals.goals
        });
      } catch (caught) {
        if (active) {
          setError(caught instanceof Error ? caught.message : "Unable to load dashboard.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      active = false;
    };
  }, [token]);

  const latestTrend = useMemo(() => {
    const months = state.trends?.months ?? [];
    return months.length > 0 ? months[months.length - 1] : undefined;
  }, [state.trends]);

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="Overview"
        title="Financial command center"
        description="Track cash flow, spending pressure, budgets, goals, and recent activity from one workspace."
      />

      <DataState loading={loading} error={error} />

      {!loading && !error ? (
        <>
          <section className="metric-grid" aria-label="Finance summary">
            <StatCard
              label="Account balance"
              value={formatMoney(state.summary?.account_balance)}
              detail="Across active accounts"
            />
            <StatCard
              label="Monthly income"
              value={formatMoney(state.summary?.totals.income)}
              tone="positive"
              detail={`${state.summary?.totals.transaction_count ?? 0} transactions`}
            />
            <StatCard
              label="Monthly expenses"
              value={formatMoney(state.summary?.totals.expense)}
              tone="warning"
              detail={`${state.summary?.totals.savings_rate_percentage ?? "0.00"}% savings rate`}
            />
            <StatCard
              label="Rolling expense"
              value={formatMoney(latestTrend?.expense)}
              tone="neutral"
              detail="Latest trend month"
            />
          </section>

          <section className="content-grid content-grid--wide-left">
            <article className="panel">
              <div className="panel-heading">
                <h2>Recent transactions</h2>
                <span>{state.transactions.length}</span>
              </div>
              <DataState empty={state.transactions.length === 0} />
              <div className="table-list">
                {state.transactions.map((transaction) => (
                  <div className="table-row" key={transaction.id}>
                    <div>
                      <strong>{transaction.description}</strong>
                      <span>{formatDate(transaction.occurred_at)}</span>
                    </div>
                    <span className={`amount amount--${transaction.transaction_type}`}>
                      {formatMoney(transaction.amount, transaction.currency)}
                    </span>
                  </div>
                ))}
              </div>
            </article>

            <article className="panel">
              <div className="panel-heading">
                <h2>Active goals</h2>
                <span>{state.goals.filter((goal) => goal.status === "active").length}</span>
              </div>
              <DataState empty={state.goals.length === 0} emptyMessage="No goals found." />
              <div className="stack-list">
                {state.goals.slice(0, 4).map((goal) => {
                  const progress = (Number(goal.current_amount) / Number(goal.target_amount || 1)) * 100;
                  return (
                    <div className="stack-item" key={goal.id}>
                      <div>
                        <strong>{goal.name}</strong>
                        <span>
                          {formatMoney(goal.current_amount, goal.currency)} of{" "}
                          {formatMoney(goal.target_amount, goal.currency)}
                        </span>
                      </div>
                      <ProgressBar value={progress} />
                    </div>
                  );
                })}
              </div>
            </article>
          </section>

          <section className="panel">
            <div className="panel-heading">
              <h2>Budget watch</h2>
              <span>{state.budgets.length}</span>
            </div>
            <DataState empty={state.budgets.length === 0} emptyMessage="No budgets found." />
            <div className="budget-strip">
              {state.budgets.slice(0, 6).map((budget) => (
                <article className="mini-card" key={budget.id}>
                  <strong>{budget.name}</strong>
                  <span>{formatMoney(budget.amount, budget.currency)}</span>
                  <small>{budget.period}</small>
                </article>
              ))}
            </div>
          </section>
        </>
      ) : null}
    </main>
  );
}
