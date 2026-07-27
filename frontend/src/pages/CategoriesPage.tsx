import { useEffect, useState, type FormEvent } from "react";

import { DataState } from "../components/DataState";
import { PageHeader } from "../components/PageHeader";
import { useAuth } from "../hooks/useAuth";
import { financeApi } from "../services/apiClient";
import type { Category, TransactionType } from "../types/api";

const palette = ["#2b7a78", "#3a7d44", "#a16207", "#b42318", "#2563eb", "#7c3aed"];

export function CategoriesPage() {
  const { token } = useAuth();
  const [categories, setCategories] = useState<Category[]>([]);
  const [form, setForm] = useState({
    name: "",
    category_type: "expense" as TransactionType,
    color: palette[0],
    icon: "circle"
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadCategories() {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await financeApi.listCategories(token);
      setCategories(response.categories);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load categories.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadCategories();
  }, [token]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) {
      return;
    }
    setSaving(true);
    setError(null);
    try {
      await financeApi.createCategory(token, { ...form, parent_id: null });
      setForm({ name: "", category_type: "expense", color: palette[0], icon: "circle" });
      await loadCategories();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to save category.");
    } finally {
      setSaving(false);
    }
  }

  async function handleDeactivate(categoryId: string) {
    if (!token) {
      return;
    }
    setError(null);
    try {
      await financeApi.deactivateCategory(token, categoryId);
      await loadCategories();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to update category.");
    }
  }

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="Categories"
        title="Spending taxonomy"
        description="Create reusable income and expense groups for reports, budgets, and agent tools."
      />

      <section className="content-grid content-grid--wide-right">
        <form className="form-card" onSubmit={handleSubmit}>
          <h2>Add category</h2>
          <label>
            Name
            <input
              required
              value={form.name}
              onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
            />
          </label>
          <label>
            Type
            <select
              value={form.category_type}
              onChange={(event) =>
                setForm((current) => ({ ...current, category_type: event.target.value as TransactionType }))
              }
            >
              <option value="expense">Expense</option>
              <option value="income">Income</option>
            </select>
          </label>
          <label>
            Icon
            <input
              required
              value={form.icon}
              onChange={(event) => setForm((current) => ({ ...current, icon: event.target.value }))}
            />
          </label>
          <fieldset className="swatch-field">
            <legend>Color</legend>
            <div className="swatch-row">
              {palette.map((color) => (
                <button
                  key={color}
                  type="button"
                  className={form.color === color ? "swatch swatch--active" : "swatch"}
                  style={{ background: color }}
                  onClick={() => setForm((current) => ({ ...current, color }))}
                  aria-label={color}
                />
              ))}
            </div>
          </fieldset>
          <button type="submit" className="primary-button" disabled={saving}>
            {saving ? "Saving" : "Save category"}
          </button>
        </form>

        <article className="panel">
          <div className="panel-heading">
            <h2>Category library</h2>
            <span>{categories.length}</span>
          </div>
          <DataState loading={loading} error={error} empty={!loading && categories.length === 0} />
          <div className="card-grid">
            {categories.map((category) => (
              <article className="entity-card" key={category.id}>
                <div className="entity-heading">
                  <span className="color-dot" style={{ background: category.color }} />
                  <strong>{category.name}</strong>
                </div>
                <span className="muted">{category.category_type}</span>
                <div className="entity-actions">
                  <span className={category.is_active ? "status-tag" : "status-tag status-tag--muted"}>
                    {category.is_active ? "active" : "inactive"}
                  </span>
                  {category.is_active ? (
                    <button type="button" className="ghost-button" onClick={() => handleDeactivate(category.id)}>
                      Deactivate
                    </button>
                  ) : null}
                </div>
              </article>
            ))}
          </div>
        </article>
      </section>
    </main>
  );
}
