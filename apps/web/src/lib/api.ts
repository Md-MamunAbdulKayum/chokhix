// Thin fetch client for the Chokhix API.
//
// In development the Vite dev server proxies /admin, /api, and /health to the
// backend, so relative URLs work with no CORS. In production the dashboard is
// expected to be served from the same origin as the API. Override the base with
// VITE_API_BASE if the two are hosted separately.
import type {
  AuthResponse,
  RequestEvent,
  RequestEventPage,
  RequestFilters,
  SettingsResponse,
  StatsResponse,
} from "./types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { Accept: "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    let message = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (body?.detail) message = String(body.detail);
    } catch {
      // Non-JSON error body; keep the status-line message.
    }
    throw new ApiError(res.status, message);
  }
  return (await res.json()) as T;
}

// Build a query string from defined filter values only.
function toQuery(filters: RequestFilters): string {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== null && value !== "") {
      params.set(key, String(value));
    }
  }
  const qs = params.toString();
  return qs ? `?${qs}` : "";
}

export const api = {
  stats: () => request<StatsResponse>("/admin/api/v1/stats"),

  settings: () => request<SettingsResponse>("/admin/api/v1/settings"),

  listRequests: (filters: RequestFilters = {}) =>
    request<RequestEventPage>(`/admin/api/v1/requests${toQuery(filters)}`),

  getRequest: (id: string) =>
    request<RequestEvent>(`/admin/api/v1/requests/${encodeURIComponent(id)}`),

  clearRequests: () =>
    request<{ cleared: number }>("/admin/api/v1/requests", {
      method: "DELETE",
    }),

  // Fire one of the auth-test endpoints (used by the Playground page).
  testAuth: (
    kind: "basic" | "bearer" | "apikey" | "custom-header",
    headers: Record<string, string>,
  ) =>
    fetch(`${API_BASE}/api/v1/auth/${kind}`, {
      method: "GET",
      headers: { Accept: "application/json", ...headers },
    }).then(async (res) => ({
      status: res.status,
      body: (await res.json()) as AuthResponse,
    })),
};
