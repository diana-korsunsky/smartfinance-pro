import { useState, type FormEvent } from "react";

import { useAuth } from "../hooks/useAuth";

type AuthMode = "login" | "register";

export function AuthPage() {
  const { login, register, error, clearError } = useAuth();
  const [mode, setMode] = useState<AuthMode>("login");
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    email: "",
    password: "",
    first_name: "",
    last_name: ""
  });

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(form.email, form.password);
      } else {
        await register(form);
      }
    } catch {
      return;
    } finally {
      setSubmitting(false);
    }
  }

  function switchMode(nextMode: AuthMode) {
    clearError();
    setMode(nextMode);
  }

  return (
    <main className="auth-screen">
      <section className="auth-panel" aria-labelledby="auth-title">
        <div className="auth-intro">
          <span className="eyebrow">Milestone 7</span>
          <h1 id="auth-title">SmartFinance Pro</h1>
          <p>AI-powered finance management with protected data workflows and real-time assistant responses.</p>
        </div>

        <form className="form-card auth-form" onSubmit={handleSubmit}>
          <div className="segmented-control" aria-label="Authentication mode">
            <button
              type="button"
              className={mode === "login" ? "segment segment--active" : "segment"}
              onClick={() => switchMode("login")}
            >
              Login
            </button>
            <button
              type="button"
              className={mode === "register" ? "segment segment--active" : "segment"}
              onClick={() => switchMode("register")}
            >
              Register
            </button>
          </div>

          {mode === "register" ? (
            <div className="field-grid field-grid--two">
              <label>
                First name
                <input
                  required
                  value={form.first_name}
                  onChange={(event) => setForm((current) => ({ ...current, first_name: event.target.value }))}
                />
              </label>
              <label>
                Last name
                <input
                  required
                  value={form.last_name}
                  onChange={(event) => setForm((current) => ({ ...current, last_name: event.target.value }))}
                />
              </label>
            </div>
          ) : null}

          <label>
            Email
            <input
              required
              type="email"
              value={form.email}
              onChange={(event) => setForm((current) => ({ ...current, email: event.target.value }))}
            />
          </label>

          <label>
            Password
            <input
              required
              minLength={8}
              type="password"
              value={form.password}
              onChange={(event) => setForm((current) => ({ ...current, password: event.target.value }))}
            />
          </label>

          {error ? <div className="form-error">{error}</div> : null}

          <button type="submit" className="primary-button" disabled={submitting}>
            {submitting ? "Please wait" : mode === "login" ? "Login" : "Create account"}
          </button>
        </form>
      </section>
    </main>
  );
}
