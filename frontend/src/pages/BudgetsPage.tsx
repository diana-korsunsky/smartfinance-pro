import { useEffect, useMemo, useState, type FormEvent } from "react";

import { DataState } from "../components/DataState";
import { PageHeader } from "../components/PageHeader";
import { ProgressBar } from "../components/ProgressBar";
import { useAuth } from "../hooks/useAuth";
import { financeApi, reportApi } from "../services/apiClient";
import type { Budget, BudgetPerformance, Category } from "../types/api";
import { currentMonthInput, formatDate, formatMoney, parseMonthInput } from "../utils/formatters";

const currentMonth = currentMonthInput();

const initialForm = {
  name: "",
  category_id: "",
  amount: "",
  currency: "USD",
  period: "monthly" as const,
  start_date: `${currentMonth.monthValue}-01`,
  end_date: ""
};

export function BudgetsPage() {
  const { token } = useAuth();
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [performance, setPerformance] = useState<BudgetPerformance[]>([]);
  const [monthValue, setMonthValue] = useState(currentMonth.monthValue);
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadBudgets() {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const { year, month } = parseMonthInput(monthValue);
      const [budgetResponse, categoryResponse, performanceResponse] = await Promise.all([
        financeApi.listBudgets(token),
        financeApi.listCategories(token, "expense"),
        reportApi.getBudgetPerformance(token, year, month)
      ]);
      setBudgets(budgetResponse.budgets);
      setCategories(categoryResponse.categories);
      setPerformance(performanceResponse.report.budgets);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load budgets.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadBudgets();
  }, [monthValue, token]);

  const activeCategories = useMemo(() => categories.filter((category) => category.is_active), [categories]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) {
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await financeApi.createBudget(token, {
        name: form.name,
        category_id: form.category_id || null,
        amount: form.amount,
        currency: form.currency,
        period: form.period,
        start_date: form.start_date,
        end_date: form.end_date || null
      });
      setForm(initialForm);
      await loadBudgets();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to save budget.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDeactivate(budgetId: string) {
    if (!token) {
      return;
    }
    setError(null);
    try {
      await financeApi.deactivateBudget(token, budgetId);
      await loadBudgets();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update budget.");
    }
  }

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="Budgets"
        title="Limit tracking"
        description="Set monthly spending boundaries and watch actual usage against each budget."
        actions={
          <input type="month" value={monthValue} onChange={(event) => setMonthValue(event.target.value)} />
        }
      />

      <section className="content-grid content-grid--wide-right">
        <form className="form-card" onSubmit={handleSubmit}>
          <h2>Add budget</h2>
          <label>
            Name
            <input
              required
              value={form.name}
              onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
            />
          </label>
          <label>
            Category
            <select
              value={form.category_id}
              onChange={(event) => setForm((current) => ({ ...current, category_id: event.target.value }))}
            >
              <option value="">All expenses</option>
              {activeCategories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>
          <div className="field-grid field-grid--two">
            <label>
              Amount
              <input
                required
                min="0.01"
                step="0.01"
                type="number"
                value={form.amount}
                onChange={(event) => setForm((current) => ({ ...current, amount: event.target.value }))}
              />
            </label>
            <label>
              Currency
              <input
                required
                maxLength={3}
                value={form.currency}
                onChange={(event) =>
                  setForm((current) => ({ ...current, currency: event.target.value.toUpperCase() }))
                }
              />
            </label>
          </div>
          <div className="field-grid field-grid--two">
            <label>
              Start date
              <input
                required
                type="date"
                value={form.start_date}
                onChange={(event) => setForm((current) => ({ ...current, start_date: event.target.value }))}
              />
            </label>
            <label>
              End date
              <input
                type="date"
                value={form.end_date}
                onChange={(event) => setForm((current) => ({ ...current, end_date: event.target.value }))}
              />
            </label>
          </div>
          <button type="submit" className="primary-button" disabled={saving}>
            {saving ? "Saving" : "Save budget"}
          </button>
        </form>

        <article className="panel">
          <div className="panel-heading">
            <h2>Budget performance</h2>
            <span>{performance.length}</span>
          </div>
          <DataState loading={loading} error={error} empty={!loading && performance.length === 0} />
          <div className="stack-list">
            {performance.map((budget) => (
              <div className="stack-item" key={budget.budget_id}>
                <div>
                  <strong>{budget.budget_name}</strong>
                  <span>
                    {formatMoney(budget.spent)} spent of {formatMoney(budget.amount)}
                  </span>
                </div>
                <ProgressBar
                  value={Number(budget.utilization_percentage)}
                  label={`${budget.utilization_percentage}% · ${budget.status}`}
                />
              </div>
            ))}
          </div>

          <div className="panel-heading panel-heading--spaced">
            <h2>Configured budgets</h2>
            <span>{budgets.length}</span>
          </div>
          <div className="card-grid">
            {budgets.map((budget) => (
              <article className="entity-card" key={budget.id}>
                <strong>{budget.name}</strong>
                <span>{formatMoney(budget.amount, budget.currency)}</span>
                <small>
                  {formatDate(budget.start_date)} to {formatDate(budget.end_date)}
                </small>
                {budget.is_active ? (
                  <button type="button" className="ghost-button" onClick={() => handleDeactivate(budget.id)}>
                    Deactivate
                  </button>
                ) : (
                  <span className="status-tag status-tag--muted">inactive</span>
                )}
              </article>
            ))}
          </div>
        </article>
      </section>
    </main>
  );
}
