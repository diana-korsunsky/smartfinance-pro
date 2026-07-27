import { useEffect, useState, type FormEvent } from "react";

import { DataState } from "../components/DataState";
import { PageHeader } from "../components/PageHeader";
import { ProgressBar } from "../components/ProgressBar";
import { useAuth } from "../hooks/useAuth";
import { financeApi } from "../services/apiClient";
import type { Goal } from "../types/api";
import { formatDate, formatMoney } from "../utils/formatters";

type GoalFormState = {
  name: string;
  target_amount: string;
  current_amount: string;
  currency: string;
  target_date: string;
  priority: "low" | "medium" | "high";
  status: "active" | "completed" | "cancelled";
  description: string;
};

const initialForm: GoalFormState = {
  name: "",
  target_amount: "",
  current_amount: "0.00",
  currency: "USD",
  target_date: "",
  priority: "medium" as const,
  status: "active" as const,
  description: ""
};

export function GoalsPage() {
  const { token } = useAuth();
  const [goals, setGoals] = useState<Goal[]>([]);
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadGoals() {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await financeApi.listGoals(token);
      setGoals(response.goals);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load goals.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadGoals();
  }, [token]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) {
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await financeApi.createGoal(token, {
        name: form.name,
        target_amount: form.target_amount,
        current_amount: form.current_amount,
        currency: form.currency,
        target_date: form.target_date || null,
        priority: form.priority,
        status: form.status,
        description: form.description || null
      });
      setForm(initialForm);
      await loadGoals();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to save goal.");
    } finally {
      setSaving(false);
    }
  }

  async function handleCancel(goalId: string) {
    if (!token) {
      return;
    }
    setError(null);
    try {
      await financeApi.cancelGoal(token, goalId);
      await loadGoals();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update goal.");
    }
  }

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="Goals"
        title="Goal planning"
        description="Track savings targets and review progress toward each financial objective."
      />

      <section className="content-grid content-grid--wide-right">
        <form className="form-card" onSubmit={handleSubmit}>
          <h2>Add goal</h2>
          <label>
            Name
            <input
              required
              value={form.name}
              onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
            />
          </label>
          <div className="field-grid field-grid--two">
            <label>
              Target amount
              <input
                required
                min="0.01"
                step="0.01"
                type="number"
                value={form.target_amount}
                onChange={(event) => setForm((current) => ({ ...current, target_amount: event.target.value }))}
              />
            </label>
            <label>
              Current amount
              <input
                required
                min="0"
                step="0.01"
                type="number"
                value={form.current_amount}
                onChange={(event) => setForm((current) => ({ ...current, current_amount: event.target.value }))}
              />
            </label>
          </div>
          <div className="field-grid field-grid--two">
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
            <label>
              Priority
              <select
                value={form.priority}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    priority: event.target.value as "low" | "medium" | "high"
                  }))
                }
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </label>
          </div>
          <label>
            Target date
            <input
              type="date"
              value={form.target_date}
              onChange={(event) => setForm((current) => ({ ...current, target_date: event.target.value }))}
            />
          </label>
          <label>
            Description
            <textarea
              rows={4}
              value={form.description}
              onChange={(event) => setForm((current) => ({ ...current, description: event.target.value }))}
            />
          </label>
          <button type="submit" className="primary-button" disabled={saving}>
            {saving ? "Saving" : "Save goal"}
          </button>
        </form>

        <article className="panel">
          <div className="panel-heading">
            <h2>Goals</h2>
            <span>{goals.length}</span>
          </div>
          <DataState loading={loading} error={error} empty={!loading && goals.length === 0} />
          <div className="stack-list">
            {goals.map((goal) => {
              const progress = (Number(goal.current_amount) / Number(goal.target_amount || 1)) * 100;
              return (
                <div className="stack-item stack-item--framed" key={goal.id}>
                  <div>
                    <strong>{goal.name}</strong>
                    <span>
                      {formatMoney(goal.current_amount, goal.currency)} of{" "}
                      {formatMoney(goal.target_amount, goal.currency)}
                    </span>
                    <small>
                      {goal.priority} priority · {formatDate(goal.target_date)}
                    </small>
                  </div>
                  <ProgressBar value={progress} label={`${progress.toFixed(1)}%`} />
                  {goal.status === "active" ? (
                    <button type="button" className="ghost-button" onClick={() => handleCancel(goal.id)}>
                      Cancel goal
                    </button>
                  ) : (
                    <span className="status-tag status-tag--muted">{goal.status}</span>
                  )}
                </div>
              );
            })}
          </div>
        </article>
      </section>
    </main>
  );
}
