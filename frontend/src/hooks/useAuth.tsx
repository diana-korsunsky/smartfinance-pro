import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { authApi } from "../services/apiClient";
import type { AuthTokens, User } from "../types/api";

const storageKey = "smartfinance.session";

type StoredSession = {
  user: User;
  tokens: AuthTokens;
};

type AuthContextValue = {
  user: User | null;
  token: string | null;
  loading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: {
    email: string;
    password: string;
    first_name: string;
    last_name: string;
  }) => Promise<void>;
  logout: () => void;
  clearError: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<StoredSession | null>(() => readStoredSession());
  const [loading, setLoading] = useState(Boolean(session));
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function hydrateProfile() {
      if (!session?.tokens.access_token) {
        setLoading(false);
        return;
      }

      try {
        const response = await authApi.getProfile(session.tokens.access_token);
        if (!active) {
          return;
        }
        const nextSession = { ...session, user: response.user };
        setSession(nextSession);
        writeStoredSession(nextSession);
      } catch {
        if (active) {
          clearStoredSession();
          setSession(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    hydrateProfile();

    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    setError(null);
    const response = await authApi.login(email, password);
    const nextSession = { user: response.user, tokens: response.tokens };
    setSession(nextSession);
    writeStoredSession(nextSession);
  }, []);

  const register = useCallback(
    async (payload: { email: string; password: string; first_name: string; last_name: string }) => {
      setError(null);
      const response = await authApi.register(payload);
      const nextSession = { user: response.user, tokens: response.tokens };
      setSession(nextSession);
      writeStoredSession(nextSession);
    },
    []
  );

  const logout = useCallback(() => {
    clearStoredSession();
    setSession(null);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user: session?.user ?? null,
      token: session?.tokens.access_token ?? null,
      loading,
      error,
      login: async (email: string, password: string) => {
        try {
          await login(email, password);
        } catch (caught) {
          setError(caught instanceof Error ? caught.message : "Login failed.");
          throw caught;
        }
      },
      register: async (payload) => {
        try {
          await register(payload);
        } catch (caught) {
          setError(caught instanceof Error ? caught.message : "Registration failed.");
          throw caught;
        }
      },
      logout,
      clearError: () => setError(null)
    }),
    [error, loading, login, logout, register, session]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider.");
  }
  return context;
}

function readStoredSession(): StoredSession | null {
  try {
    const raw = window.localStorage.getItem(storageKey);
    return raw ? (JSON.parse(raw) as StoredSession) : null;
  } catch {
    return null;
  }
}

function writeStoredSession(session: StoredSession): void {
  window.localStorage.setItem(storageKey, JSON.stringify(session));
}

function clearStoredSession(): void {
  window.localStorage.removeItem(storageKey);
}
