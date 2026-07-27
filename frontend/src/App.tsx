import { useState } from "react";

import { AppLayout, type PageKey } from "./components/AppLayout";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import { AiChatPage } from "./pages/AiChatPage";
import { AuthPage } from "./pages/AuthPage";
import { BudgetsPage } from "./pages/BudgetsPage";
import { CategoriesPage } from "./pages/CategoriesPage";
import { DashboardPage } from "./pages/DashboardPage";
import { GoalsPage } from "./pages/GoalsPage";
import { ReportsPage } from "./pages/ReportsPage";
import { TransactionsPage } from "./pages/TransactionsPage";

function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  );
}

function AppRoutes() {
  const { user, loading } = useAuth();
  const [activePage, setActivePage] = useState<PageKey>("dashboard");

  if (loading) {
    return (
      <main className="boot-screen">
        <div className="brand-mark">S</div>
        <strong>Loading workspace</strong>
      </main>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  return (
    <AppLayout activePage={activePage} onNavigate={setActivePage}>
      {renderPage(activePage)}
    </AppLayout>
  );
}

function renderPage(page: PageKey) {
  if (page === "transactions") {
    return <TransactionsPage />;
  }
  if (page === "categories") {
    return <CategoriesPage />;
  }
  if (page === "budgets") {
    return <BudgetsPage />;
  }
  if (page === "goals") {
    return <GoalsPage />;
  }
  if (page === "reports") {
    return <ReportsPage />;
  }
  if (page === "chat") {
    return <AiChatPage />;
  }
  return <DashboardPage />;
}

export default App;
