import { useEffect, useMemo, useState } from "react";

import { getDatabaseHealth, getHealth, type DatabaseHealthResponse, type HealthResponse } from "./services/apiClient";

type Loadable<T> = {
  data: T | null;
  error: string | null;
  loading: boolean;
};

const initialState = { data: null, error: null, loading: true };

function App() {
  const [health, setHealth] = useState<Loadable<HealthResponse>>(initialState);
  const [database, setDatabase] = useState<Loadable<DatabaseHealthResponse>>(initialState);

  useEffect(() => {
    let active = true;

    async function loadStatus() {
      try {
        const [apiHealth, databaseHealth] = await Promise.all([getHealth(), getDatabaseHealth()]);
        if (!active) {
          return;
        }
        setHealth({ data: apiHealth, error: null, loading: false });
        setDatabase({ data: databaseHealth, error: null, loading: false });
      } catch (error) {
        if (!active) {
          return;
        }
        const message = error instanceof Error ? error.message : "Unable to reach the backend.";
        setHealth({ data: null, error: message, loading: false });
        setDatabase({ data: null, error: message, loading: false });
      }
    }

    loadStatus();

    return () => {
      active = false;
    };
  }, []);

  const readinessLabel = useMemo(() => {
    if (health.loading || database.loading) {
      return "Checking services";
    }

    if (health.data?.status === "ok" && database.data?.database === "available") {
      return "Foundation ready";
    }

    return "Needs attention";
  }, [database.data?.database, database.loading, health.data?.status, health.loading]);

  return (
    <main className="app-shell">
      <section className="workspace-panel" aria-labelledby="page-title">
        <div className="title-row">
          <div>
            <p className="eyebrow">Milestone 1</p>
            <h1 id="page-title">SmartFinance Pro</h1>
          </div>
          <span className="readiness-badge">{readinessLabel}</span>
        </div>

        <div className="status-grid" aria-label="System status">
          <StatusPanel
            label="Flask API"
            state={health.loading ? "loading" : health.error ? "error" : "ready"}
            detail={health.data?.service ?? health.error ?? "Waiting for backend response"}
          />
          <StatusPanel
            label="PostgreSQL"
            state={database.loading ? "loading" : database.error ? "error" : "ready"}
            detail={database.data?.database ?? database.error ?? "Waiting for database check"}
          />
          <StatusPanel label="React Client" state="ready" detail="TypeScript app shell is running" />
        </div>

        <div className="next-panel">
          <h2>Current foundation</h2>
          <p>
            The project now has a versioned backend API, environment-driven configuration, a database connection, and
            a frontend shell that can verify the stack is alive.
          </p>
        </div>
      </section>
    </main>
  );
}

type StatusPanelProps = {
  label: string;
  state: "ready" | "loading" | "error";
  detail: string;
};

function StatusPanel({ label, state, detail }: StatusPanelProps) {
  return (
    <article className="status-panel">
      <div className="status-heading">
        <h2>{label}</h2>
        <span className={`status-pill status-pill--${state}`}>{state}</span>
      </div>
      <p>{detail}</p>
    </article>
  );
}

export default App;
