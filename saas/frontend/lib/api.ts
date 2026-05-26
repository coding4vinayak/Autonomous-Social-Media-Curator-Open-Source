// Typed fetch wrapper for the backend.
const API = process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || "http://localhost:8000";

export class APIError extends Error {
  constructor(public status: number, public detail: string) {
    super(`${status}: ${detail}`);
  }
}

export function getToken(): string | null {
  return typeof window !== "undefined" ? localStorage.getItem("token") : null;
}

export function setToken(t: string | null): void {
  if (typeof window === "undefined") return;
  if (t) localStorage.setItem("token", t);
  else localStorage.removeItem("token");
}

export async function api<T = any>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const res = await fetch(`${API}/v1${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init.headers || {}),
    },
  });
  if (!res.ok) {
    let detail = await res.text();
    try {
      detail = JSON.parse(detail).detail || detail;
    } catch {}
    if (res.status === 401 && typeof window !== "undefined") {
      setToken(null);
      if (!window.location.pathname.startsWith("/login")) window.location.href = "/login";
    }
    throw new APIError(res.status, detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}
