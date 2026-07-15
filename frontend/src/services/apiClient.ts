import { environment } from "../config/environment";

export type HealthResponse = {
  service: string;
  environment: string;
  status: "ok";
};

export type DatabaseHealthResponse = {
  service: string;
  status: "ok" | "unhealthy";
  database: "available" | "unavailable";
  detail?: string;
};

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${environment.apiBaseUrl}${path}`, {
    headers: {
      Accept: "application/json"
    }
  });

  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/health");
}

export function getDatabaseHealth(): Promise<DatabaseHealthResponse> {
  return request<DatabaseHealthResponse>("/health/database");
}
