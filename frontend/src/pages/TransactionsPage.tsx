import { useEffect, useMemo, useState, type FormEvent } from "react";

import { DataState } from "../components/DataState";
import { PageHeader } from "../components/PageHeader";
import { useAuth } from "../hooks/useAuth";
import { financeApi } from "../services/apiClient";
import type { Account, Category, Transaction, TransactionType } from "../types/api";
import { formatDate, formatMoney, toDateTimeLocalValue } from "../utils/formatters";

function createTransactionForm(accountId = "", currency = "USD") {
  return {
    account_id: accountId,
    category_id: "",
    transaction_type: "expense" as TransactionType,
    amount: "",
    currency,
    occurred_at: toDateTimeLocalValue(),
    description: "",
    merchant: ""
  };
}

export function TransactionsPage() {
  const { token } = useAuth();
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [filter, setFilter] = useState<"all" | TransactionType>("all");
  const [form, setForm] = useState(() => createTransactionForm());
  const [editingTransactionId, setEditingTransactionId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadTransactions() {
    if (!token) {
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const [accountResponse, transactionResponse, categoryResponse] = await Promise.all([
        financeApi.listAccounts(token),
        financeApi.listTransactions(token, filter === "all" ? {} : { type: filter }),
        financeApi.listCategories(token)
      ]);
      setAccounts(accountResponse.accounts);
      setTransactions(transactionResponse.transactions);
      setCategories(categoryResponse.categories);
      setForm((current) =>
        current.account_id || accountResponse.accounts.length === 0
          ? current
          : {
              ...current,
              account_id: accountResponse.accounts[0].id,
              currency: accountResponse.accounts[0].currency
            }
      );
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load transactions.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTransactions();
  }, [filter, token]);

  const categoryOptions = useMemo(
    () => categories.filter((category) => category.category_type === form.transaction_type && category.is_active),
    [categories, form.transaction_type]
  );
  const accountOptions = useMemo(() => accounts.filter((account) => account.is_active), [accounts]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) {
      return;
    }
    setSaving(true);
    setError(null);
    try {
      const payload = {
        account_id: form.account_id,
        category_id: form.category_id || null,
        transaction_type: form.transaction_type,
        amount: form.amount,
        currency: form.currency,
        occurred_at: form.occurred_at,
        description: form.description,
        merchant: form.merchant || null
      };

      if (editingTransactionId) {
        await financeApi.updateTransaction(token, editingTransactionId, payload);
      } else {
        await financeApi.createTransaction(token, payload);
      }

      resetTransactionForm(form.account_id, form.currency);
      await loadTransactions();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to save transaction.");
    } finally {
      setSaving(false);
    }
  }

  function handleEdit(transaction: Transaction) {
    setError(null);
    setEditingTransactionId(transaction.id);
    setForm({
      account_id: transaction.account_id,
      category_id: transaction.category_id ?? "",
      transaction_type: transaction.transaction_type,
      amount: transaction.amount,
      currency: transaction.currency,
      occurred_at: toDateTimeLocalValue(new Date(transaction.occurred_at)),
      description: transaction.description,
      merchant: transaction.merchant ?? ""
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function resetTransactionForm(accountId = form.account_id, currency = form.currency) {
    setEditingTransactionId(null);
    setForm(createTransactionForm(accountId, currency));
  }

  async function handleDelete(transactionId: string) {
    if (!token) {
      return;
    }
    setError(null);
    try {
      await financeApi.deleteTransaction(token, transactionId);
      if (editingTransactionId === transactionId) {
        resetTransactionForm();
      }
      await loadTransactions();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to delete transaction.");
    }
  }

  return (
    <main className="page-content">
      <PageHeader
        eyebrow="Transactions"
        title="Cash movement"
        description="Record income and expenses, then review the latest activity with category and type filters."
        actions={
          <select value={filter} onChange={(event) => setFilter(event.target.value as "all" | TransactionType)}>
            <option value="all">All types</option>
            <option value="income">Income</option>
            <option value="expense">Expense</option>
          </select>
        }
      />

      <section className="content-grid content-grid--wide-right">
        <form className="form-card" onSubmit={handleSubmit}>
          <h2>{editingTransactionId ? "Edit transaction" : "Add transaction"}</h2>
          <label>
            Account
            <select
              required
              value={form.account_id}
              onChange={(event) => {
                const selectedAccount = accountOptions.find((account) => account.id === event.target.value);
                setForm((current) => ({
                  ...current,
                  account_id: event.target.value,
                  currency: selectedAccount?.currency ?? current.currency
                }));
              }}
            >
              <option value="" disabled>
                Select account
              </option>
              {accountOptions.map((account) => (
                <option key={account.id} value={account.id}>
                  {account.name} · {account.account_type} · {formatMoney(account.current_balance, account.currency)}
                </option>
              ))}
            </select>
          </label>
          <div className="field-grid field-grid--two">
            <label>
              Type
              <select
                value={form.transaction_type}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    transaction_type: event.target.value as TransactionType,
                    category_id: ""
                  }))
                }
              >
                <option value="expense">Expense</option>
                <option value="income">Income</option>
              </select>
            </label>
            <label>
              Category
              <select
                value={form.category_id}
                onChange={(event) => setForm((current) => ({ ...current, category_id: event.target.value }))}
              >
                <option value="">Uncategorized</option>
                {categoryOptions.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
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
          <label>
            Date
            <input
              required
              type="datetime-local"
              value={form.occurred_at}
              onChange={(event) => setForm((current) => ({ ...current, occurred_at: event.target.value }))}
            />
          </label>
          <label>
            Description
            <input
              required
              value={form.description}
              onChange={(event) => setForm((current) => ({ ...current, description: event.target.value }))}
            />
          </label>
          <label>
            Merchant
            <input
              value={form.merchant}
              onChange={(event) => setForm((current) => ({ ...current, merchant: event.target.value }))}
            />
          </label>
          <div className="form-actions">
            <button type="submit" className="primary-button" disabled={saving}>
              {saving ? "Saving" : editingTransactionId ? "Save changes" : "Save transaction"}
            </button>
            {editingTransactionId ? (
              <button type="button" className="secondary-button" onClick={() => resetTransactionForm()}>
                Cancel
              </button>
            ) : null}
          </div>
        </form>

        <article className="panel">
          <div className="panel-heading">
            <h2>Transaction history</h2>
            <span>{transactions.length}</span>
          </div>
          <DataState loading={loading} error={error} empty={!loading && transactions.length === 0} />
          <div className="table-list">
            {transactions.map((transaction) => (
              <div className="table-row table-row--actions" key={transaction.id}>
                <div>
                  <strong>{transaction.description}</strong>
                  <span>
                    {formatDate(transaction.occurred_at)} · {transaction.merchant ?? "No merchant"}
                  </span>
                </div>
                <span className={`amount amount--${transaction.transaction_type}`}>
                  {formatMoney(transaction.amount, transaction.currency)}
                </span>
                <button type="button" className="secondary-button" onClick={() => handleEdit(transaction)}>
                  Edit
                </button>
                <button type="button" className="icon-button" onClick={() => handleDelete(transaction.id)}>
                  Delete
                </button>
              </div>
            ))}
          </div>
        </article>
      </section>
    </main>
  );
}
