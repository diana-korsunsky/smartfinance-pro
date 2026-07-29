import { useState, type FormEvent } from "react";

import { useAuth } from "../hooks/useAuth";

type AuthMode = "login" | "register";
type AuthForm = {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
};
type AuthField = keyof AuthForm;

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const PASSWORD_MIN_LENGTH = 8;
const PASSWORD_MAX_LENGTH = 128;

export function AuthPage() {
  const { login, register, error, clearError } = useAuth();
  const [mode, setMode] = useState<AuthMode>("login");
  const [submitting, setSubmitting] = useState(false);
  const [clientErrors, setClientErrors] = useState<string[]>([]);
  const [form, setForm] = useState<AuthForm>({
    email: "",
    password: "",
    first_name: "",
    last_name: ""
  });
  const passwordRules = buildPasswordRules(form.password);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    clearError();
    const normalizedForm = normalizeForm(form);
    const validationErrors = validateAuthForm(mode, normalizedForm);
    if (validationErrors.length > 0) {
      setClientErrors(validationErrors);
      return;
    }

    setSubmitting(true);
    try {
      if (mode === "login") {
        await login(normalizedForm.email, normalizedForm.password);
      } else {
        await register(normalizedForm);
      }
    } catch {
      return;
    } finally {
      setSubmitting(false);
    }
  }

  function switchMode(nextMode: AuthMode) {
    clearError();
    setClientErrors([]);
    setMode(nextMode);
  }

  function updateField(field: AuthField, value: string) {
    clearError();
    setClientErrors([]);
    setForm((current) => ({ ...current, [field]: value }));
  }

  return (
    <main className="auth-screen">
      <section className="auth-panel" aria-labelledby="auth-title">
        <div className="auth-intro">
          <span className="eyebrow">Final Project</span>
          <h1 id="auth-title">SmartFinance Pro</h1>
          <p>AI-powered finance management with protected data workflows and real-time assistant responses.</p>
        </div>

        <form className="form-card auth-form" onSubmit={handleSubmit} noValidate>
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
                  minLength={2}
                  maxLength={100}
                  aria-invalid={clientErrors.length > 0 && mode === "register"}
                  value={form.first_name}
                  onChange={(event) => updateField("first_name", event.target.value)}
                />
              </label>
              <label>
                Last name
                <input
                  required
                  minLength={2}
                  maxLength={100}
                  aria-invalid={clientErrors.length > 0 && mode === "register"}
                  value={form.last_name}
                  onChange={(event) => updateField("last_name", event.target.value)}
                />
              </label>
            </div>
          ) : null}

          <label>
            Email
            <input
              required
              type="email"
              autoComplete="email"
              maxLength={255}
              aria-invalid={clientErrors.length > 0}
              value={form.email}
              onChange={(event) => updateField("email", event.target.value)}
            />
          </label>

          <label>
            Password
            <input
              required
              minLength={PASSWORD_MIN_LENGTH}
              maxLength={PASSWORD_MAX_LENGTH}
              type="password"
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              aria-invalid={clientErrors.length > 0}
              value={form.password}
              onChange={(event) => updateField("password", event.target.value)}
            />
          </label>

          {mode === "register" ? (
            <ul className="password-rules" aria-label="Password requirements">
              {passwordRules.map((rule) => (
                <li key={rule.label} className={rule.passed ? "password-rule password-rule--passed" : "password-rule"}>
                  {rule.label}
                </li>
              ))}
            </ul>
          ) : null}

          {clientErrors.length > 0 ? (
            <div className="form-error" role="alert">
              <strong>Check the form</strong>
              <ul>
                {clientErrors.map((clientError) => (
                  <li key={clientError}>{clientError}</li>
                ))}
              </ul>
            </div>
          ) : null}

          {error ? <div className="form-error">{error}</div> : null}

          <button type="submit" className="primary-button" disabled={submitting}>
            {submitting ? "Please wait" : mode === "login" ? "Login" : "Create account"}
          </button>
        </form>
      </section>
    </main>
  );
}

function normalizeForm(form: AuthForm): AuthForm {
  return {
    ...form,
    email: form.email.trim().toLowerCase(),
    first_name: form.first_name.trim(),
    last_name: form.last_name.trim()
  };
}

function validateAuthForm(mode: AuthMode, form: AuthForm): string[] {
  const errors: string[] = [];

  if (!EMAIL_PATTERN.test(form.email)) {
    errors.push("Enter a valid email address.");
  }

  if (mode === "register") {
    if (form.first_name.length < 2) {
      errors.push("First name must contain at least two characters.");
    }
    if (form.last_name.length < 2) {
      errors.push("Last name must contain at least two characters.");
    }
    buildPasswordRules(form.password).forEach((rule) => {
      if (!rule.passed) {
        errors.push(rule.label);
      }
    });
  } else if (!form.password) {
    errors.push("Password is required.");
  } else if (form.password.length > PASSWORD_MAX_LENGTH) {
    errors.push(`Password cannot be longer than ${PASSWORD_MAX_LENGTH} characters.`);
  }

  return errors;
}

function buildPasswordRules(password: string): Array<{ label: string; passed: boolean }> {
  return [
    {
      label: `Password must be ${PASSWORD_MIN_LENGTH}-${PASSWORD_MAX_LENGTH} characters.`,
      passed: password.length >= PASSWORD_MIN_LENGTH && password.length <= PASSWORD_MAX_LENGTH
    },
    {
      label: "Password must contain an uppercase letter.",
      passed: /[A-Z]/.test(password)
    },
    {
      label: "Password must contain a lowercase letter.",
      passed: /[a-z]/.test(password)
    },
    {
      label: "Password must contain a number.",
      passed: /\d/.test(password)
    },
    {
      label: "Password cannot contain spaces.",
      passed: !/\s/.test(password)
    }
  ];
}
