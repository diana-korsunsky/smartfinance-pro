import type { ReactNode } from "react";

import { useAuth } from "../hooks/useAuth";

export type PageKey =
  | "dashboard"
  | "transactions"
  | "categories"
  | "budgets"
  | "goals"
  | "reports"
  | "chat";

const navigation: Array<{ key: PageKey; label: string; icon: string }> = [
  { key: "dashboard", label: "Dashboard", icon: "D" },
  { key: "transactions", label: "Transactions", icon: "T" },
  { key: "categories", label: "Categories", icon: "C" },
  { key: "budgets", label: "Budgets", icon: "B" },
  { key: "goals", label: "Goals", icon: "G" },
  { key: "reports", label: "Reports", icon: "R" },
  { key: "chat", label: "AI Chat", icon: "A" }
];

type AppLayoutProps = {
  activePage: PageKey;
  onNavigate: (page: PageKey) => void;
  children: ReactNode;
};

export function AppLayout({ activePage, onNavigate, children }: AppLayoutProps) {
  const { user, logout } = useAuth();
  const fullName = `${user?.first_name ?? ""} ${user?.last_name ?? ""}`.trim();

  return (
    <div className="app-frame">
      <aside className="sidebar" aria-label="Main navigation">
        <div className="brand-block">
          <div className="brand-mark">S</div>
          <div>
            <strong>SmartFinance Pro</strong>
            <span>Finance workspace</span>
          </div>
        </div>

        <nav className="nav-list">
          {navigation.map((item) => (
            <button
              key={item.key}
              type="button"
              className={activePage === item.key ? "nav-item nav-item--active" : "nav-item"}
              onClick={() => onNavigate(item.key)}
            >
              <span aria-hidden="true">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>
      </aside>

      <div className="main-column">
        <header className="topbar">
          <div>
            <span className="topbar-label">Signed in</span>
            <strong>{fullName || user?.email}</strong>
          </div>
          <button type="button" className="ghost-button" onClick={logout}>
            Sign out
          </button>
        </header>
        {children}
      </div>
    </div>
  );
}
