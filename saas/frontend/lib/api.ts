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

async function _request(path: string, init: RequestInit = {}): Promise<any> {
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
  if (res.status === 204) return undefined;
  return res.json();
}

/**
 * Concrete-typed fetcher for SWR (returns `any`, no generic). Pass to
 * `useSWR(key, api)` and SWR resolves `data` as `any`.
 */
export const api: (path: string, init?: RequestInit) => Promise<any> = _request;

/** Generic version for typed call sites. */
export const apiTyped = <T>(path: string, init?: RequestInit): Promise<T> =>
  _request(path, init) as Promise<T>;
