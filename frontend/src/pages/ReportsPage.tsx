import { useEffect, useState } from "react";

import { DataState } from "../components/DataState";
import { PageHeader } from "../components/PageHeader";
import { ProgressBar } from "../components/ProgressBar";
import { StatCard } from "../components/StatCard";
import { useAuth } from "../hooks/useAuth";
import { reportApi } from "../services/apiClient";
import type { CategoryBreakdown, MonthlyReport, SpendingTrendReport } from "../types/api";
import { currentMonthInput, formatMoney, parseMonthInput } from "../utils/formatters";

const currentMonth = currentMonthInput();

export function ReportsPage() {
  const { token } = useAuth();
  const [monthValue, setMonthValue] = useState(currentMonth.monthValue);
  const [monthly, setMonthly] = useState<MonthlyReport | null>(null);
  const [categories, setCategories] = useState<CategoryBreakdown[]>([]);
  const [trends, setTrends] = useState<SpendingTrendReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadReports() {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const { year, month } = parseMonthInput(monthValue);
      const [monthlyResponse, categoryResponse, trendResponse] = await Promise.all([
        reportApi.getMonthly(token, year, month),
        reportApi.getCategoryReport(token, "expense"),
        reportApi.getTrends(token, 6)
      ]);
      setMonthly(monthlyResponse.report);
      setCategories(categoryResponse.report.categories);
      setTrends(trendResponse.report);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load reports.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadReports();
  }, [monthValue, token]);

  const highestExpense = Math.max(...(trends?.months.map((month) => Number(month.expense)) ?? [1]), 1);

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="Reports"
        title="Financial analytics"
        description="Review monthly performance, budget pressure, categories, and spending trends."
        actions={
          <input type="month" value={monthValue} onChange={(event) => setMonthValue(event.target.value)} />
        }
      />

      <DataState loading={loading} error={error} />

      {!loading && !error && monthly ? (
        <>
          <section className="metric-grid">
            <StatCard label="Income" value={formatMoney(monthly.totals.income)} tone="positive" />
            <StatCard label="Expenses" value={formatMoney(monthly.totals.expense)} tone="warning" />
            <StatCard label="Net cash flow" value={formatMoney(monthly.totals.net_cash_flow)} />
            <StatCard label="Savings rate" value={`${monthly.totals.savings_rate_percentage}%`} />
          </section>

          <section className="content-grid content-grid--wide-left">
            <article className="panel">
              <div className="panel-heading">
                <h2>Category spending</h2>
                <span>{categories.length}</span>
              </div>
              <DataState empty={categories.length === 0} />
              <div className="stack-list">
                {categories.map((category) => (
                  <div className="stack-item" key={`${category.category_id}-${category.category_type}`}>
                    <div>
                      <strong>{category.category_name}</strong>
                      <span>
                        {formatMoney(category.total_amount)} · {category.transaction_count} transactions
                      </span>
                    </div>
                    <ProgressBar value={Number(category.percentage)} label={`${category.percentage}%`} />
                  </div>
                ))}
              </div>
            </article>

            <article className="panel">
              <div className="panel-heading">
                <h2>Top expenses</h2>
                <span>{monthly.top_expenses.length}</span>
              </div>
              <DataState empty={monthly.top_expenses.length === 0} />
              <div className="table-list">
                {monthly.top_expenses.map((expense) => (
                  <div className="table-row" key={expense.transaction_id}>
                    <div>
                      <strong>{expense.description}</strong>
                      <span>{expense.category_name ?? "Uncategorized"}</span>
                    </div>
                    <span className="amount amount--expense">{formatMoney(expense.amount)}</span>
                  </div>
                ))}
              </div>
            </article>
          </section>

          <section className="content-grid content-grid--even">
            <article className="panel">
              <div className="panel-heading">
                <h2>Budget performance</h2>
                <span>{monthly.budget_performance.length}</span>
              </div>
              <div className="stack-list">
                {monthly.budget_performance.map((budget) => (
                  <div className="stack-item" key={budget.budget_id}>
                    <div>
                      <strong>{budget.budget_name}</strong>
                      <span>
                        {formatMoney(budget.spent)} spent · {formatMoney(budget.remaining)} remaining
                      </span>
                    </div>
                    <ProgressBar
                      value={Number(budget.utilization_percentage)}
                      label={`${budget.utilization_percentage}%`}
                    />
                  </div>
                ))}
              </div>
            </article>

            <article className="panel">
              <div className="panel-heading">
                <h2>Six-month trend</h2>
                <span>{trends?.months.length ?? 0}</span>
              </div>
              <div className="trend-chart">
                {trends?.months.map((month) => (
                  <div className="trend-bar" key={`${month.year}-${month.month}`}>
                    <div style={{ height: `${Math.max((Number(month.expense) / highestExpense) * 100, 8)}%` }} />
                    <span>
                      {month.month}/{String(month.year).slice(2)}
                    </span>
                  </div>
                ))}
              </div>
            </article>
          </section>
        </>
      ) : null}
    </main>
  );
}
