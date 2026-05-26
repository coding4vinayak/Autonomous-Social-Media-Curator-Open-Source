/**
 * Official Social Scheduler TypeScript SDK.
 *
 * @example
 *   import { SocialScheduler } from "@social-scheduler/sdk";
 *
 *   const sdk = new SocialScheduler({
 *     baseUrl: "https://api.example.com",
 *     token: process.env.SOCIAL_API_KEY,
 *   });
 *
 *   await sdk.posts.create({
 *     body: "Hello world",
 *     targets: [{ account_id: 1, scheduled_at: "2099-01-01T10:00:00Z" }],
 *   });
 */
import type {
  AccessToken,
  Account,
  AnalyticsRow,
  CalendarEntry,
  Me,
  Platform,
  Post,
  PostIn,
  WebhookEvent,
  WebhookSub,
  WebhookSubCreated,
} from "./types.js";

export * from "./types.js";

export interface ClientOptions {
  baseUrl: string;
  /** Bearer JWT or PAT (sk_...) */
  token?: string;
  /** Optional fetch override (for tests or runtimes without global fetch). */
  fetch?: typeof globalThis.fetch;
}

export class APIError extends Error {
  constructor(public status: number, public detail: string) {
    super(`${status}: ${detail}`);
    this.name = "APIError";
  }
}

export class SocialScheduler {
  private readonly baseUrl: string;
  private readonly fetchImpl: typeof fetch;
  private token: string | undefined;

  readonly auth: AuthAPI;
  readonly accounts: AccountsAPI;
  readonly posts: PostsAPI;
  readonly calendar: CalendarAPI;
  readonly analytics: AnalyticsAPI;
  readonly webhooks: WebhooksAPI;
  readonly ai: AIAPI;
  readonly reports: ReportsAPI;

  constructor(opts: ClientOptions) {
    this.baseUrl = opts.baseUrl.replace(/\/$/, "");
    this.token = opts.token;
    this.fetchImpl = opts.fetch ?? globalThis.fetch.bind(globalThis);
    this.auth = new AuthAPI(this);
    this.accounts = new AccountsAPI(this);
    this.posts = new PostsAPI(this);
    this.calendar = new CalendarAPI(this);
    this.analytics = new AnalyticsAPI(this);
    this.webhooks = new WebhooksAPI(this);
    this.ai = new AIAPI(this);
    this.reports = new ReportsAPI(this);
  }

  setToken(token: string | undefined): void {
    this.token = token;
  }

  /** @internal */
  async request<T>(
    method: string,
    path: string,
    init: { body?: unknown; query?: Record<string, unknown>; raw?: boolean } = {},
  ): Promise<T> {
    const qs = init.query
      ? "?" +
        Object.entries(init.query)
          .filter(([, v]) => v !== undefined && v !== null)
          .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`)
          .join("&")
      : "";
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (this.token) headers["Authorization"] = `Bearer ${this.token}`;
    const res = await this.fetchImpl(`${this.baseUrl}/v1${path}${qs}`, {
      method,
      headers,
      body: init.body !== undefined ? JSON.stringify(init.body) : undefined,
    });
    if (!res.ok) {
      let detail = await res.text();
      try {
        detail = JSON.parse(detail).detail ?? detail;
      } catch {
        /* ignore */
      }
      throw new APIError(res.status, detail);
    }
    if (init.raw) return (await res.arrayBuffer()) as unknown as T;
    if (res.status === 204) return undefined as T;
    return (await res.json()) as T;
  }
}

class AuthAPI {
  constructor(private readonly c: SocialScheduler) {}

  signup(payload: { email: string; password: string; org_name: string }): Promise<AccessToken> {
    return this.c.request("POST", "/auth/signup", { body: payload });
  }
  login(payload: { email: string; password: string }): Promise<AccessToken> {
    return this.c.request("POST", "/auth/login", { body: payload });
  }
  me(): Promise<Me> {
    return this.c.request("GET", "/auth/me");
  }
  forgotPassword(email: string): Promise<{ ok: true }> {
    return this.c.request("POST", "/auth/forgot-password", { body: { email } });
  }
  resetPassword(token: string, password: string): Promise<{ ok: true }> {
    return this.c.request("POST", "/auth/reset-password", { body: { token, password } });
  }
}

class AccountsAPI {
  constructor(private readonly c: SocialScheduler) {}

  list(): Promise<Account[]> {
    return this.c.request("GET", "/accounts/");
  }
  platforms(): Promise<Array<{ key: Platform; name: string; max_chars: number }>> {
    return this.c.request("GET", "/accounts/platforms");
  }
  connect(payload: { platform: Platform; handle: string; credentials: Record<string, unknown> }): Promise<Account> {
    return this.c.request("POST", "/accounts/", { body: payload });
  }
  disconnect(id: number): Promise<{ ok: true }> {
    return this.c.request("DELETE", `/accounts/${id}`);
  }
}

class PostsAPI {
  constructor(private readonly c: SocialScheduler) {}

  list(status?: string): Promise<Post[]> {
    return this.c.request("GET", "/posts/", { query: { status } });
  }
  create(payload: PostIn): Promise<Post> {
    return this.c.request("POST", "/posts/", { body: payload });
  }
  delete(id: number): Promise<{ ok: true }> {
    return this.c.request("DELETE", `/posts/${id}`);
  }
}

class CalendarAPI {
  constructor(private readonly c: SocialScheduler) {}

  feed(start: Date, end: Date): Promise<CalendarEntry[]> {
    return this.c.request("GET", "/calendar/", {
      query: { start: start.toISOString(), end: end.toISOString() },
    });
  }
}

class AnalyticsAPI {
  constructor(private readonly c: SocialScheduler) {}

  summary(days = 30): Promise<AnalyticsRow[]> {
    return this.c.request("GET", "/analytics/summary", { query: { days } });
  }
}

class WebhooksAPI {
  constructor(private readonly c: SocialScheduler) {}

  events(): Promise<string[]> {
    return this.c.request("GET", "/webhook-subs/events");
  }
  list(): Promise<WebhookSub[]> {
    return this.c.request("GET", "/webhook-subs/");
  }
  create(payload: { url: string; events?: WebhookEvent[]; description?: string }): Promise<WebhookSubCreated> {
    return this.c.request("POST", "/webhook-subs/", { body: payload });
  }
  delete(id: number): Promise<{ ok: true }> {
    return this.c.request("DELETE", `/webhook-subs/${id}`);
  }
  deliveries(id: number): Promise<Array<{
    id: number; event: string; attempt: number;
    status_code: number | null; error: string;
    delivered_at: string | null; created_at: string;
  }>> {
    return this.c.request("GET", `/webhook-subs/${id}/deliveries`);
  }
}

class AIAPI {
  constructor(private readonly c: SocialScheduler) {}

  caption(payload: { topic: string; platform?: Platform; tone?: string; audience?: string }): Promise<{ text: string }> {
    return this.c.request("POST", "/ai/caption", { body: payload });
  }
  rewrite(body: string, platform: Platform): Promise<{ text: string }> {
    return this.c.request("POST", "/ai/rewrite", { body: { body, platform } });
  }
  hashtags(body: string, platform: Platform = "twitter", limit = 5): Promise<{ tags: string[] }> {
    return this.c.request("POST", "/ai/hashtags", { body: { body, platform, limit } });
  }
}

class ReportsAPI {
  constructor(private readonly c: SocialScheduler) {}

  /** Returns the PDF as an ArrayBuffer; write to disk or stream to the user. */
  analyticsPdf(days = 30): Promise<ArrayBuffer> {
    return this.c.request("GET", "/reports/analytics.pdf", { query: { days }, raw: true });
  }
}
