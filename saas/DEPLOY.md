# Deployment guide

This is a self-hostable SaaS. Code-side it's production-ready (encryption,
migrations, RBAC, tests, CI, Docker). The remaining steps are operational —
register OAuth apps, provision infra, and turn things on.

## 1. Generate secrets

```bash
# Application secret (JWT signing)
python -c "import secrets; print(secrets.token_urlsafe(64))"

# Fernet key (encrypts OAuth tokens at rest)
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Put both into `.env` as `SECRET_KEY` and `FERNET_KEY`. **Both are required in
non-`dev` environments.** Rotate by issuing new values and re-encrypting; the
audit log will reflect every credential change.

## 2. Provision infra

You need:

- **Postgres 14+** (managed: RDS, Supabase, Neon, Railway).
- **Redis 6+** for Celery broker + result backend (managed: Upstash, ElastiCache).
- A way to run two long-lived processes per backend deploy: `api` (gunicorn)
  and `worker` (celery). `beat` is a single-instance scheduler.

For a quick start everything is in `docker-compose.prod.yml`:

```bash
cp .env.example .env  # then fill secrets
docker compose -f docker-compose.prod.yml up -d --build
```

## 3. Run migrations

```bash
docker compose -f docker-compose.prod.yml exec api alembic upgrade head
```

The `api` service runs `alembic upgrade head` on container start, so this
manual step is only needed for one-off migrations on hosted Postgres.

## 4. Register OAuth apps (per platform)

Each platform has its own developer portal. You need to register an app and
paste its client ID / secret into `.env`. The redirect URI to register is:

```
{API_URL}/v1/oauth/{platform}/callback
```

| Platform   | Where                                                         | Notes                                       |
| ---------- | ------------------------------------------------------------- | ------------------------------------------- |
| X / Twitter| developer.twitter.com → "Project" → OAuth 2.0                 | Free tier ok; user-context scopes           |
| LinkedIn   | linkedin.com/developers → "Sign In with LinkedIn"             | Add `w_member_social` scope                 |
| Facebook   | developers.facebook.com → Pages API                           | Required: business verification             |
| Instagram  | Same Facebook app + IG Business permissions                   | **Requires app review for publishing**      |
| Threads    | developers.facebook.com → Threads API                         | **App review required**                     |
| TikTok     | developers.tiktok.com → Content Posting API                   | **App review required**                     |
| YouTube    | console.cloud.google.com → YouTube Data API v3                | OAuth consent screen + verification         |
| Pinterest  | developers.pinterest.com                                      | **App review required for publish**         |
| Reddit     | reddit.com/prefs/apps                                         | "script" type works for self-hosted         |
| Mastodon   | per-instance: `Settings → Development → New application`      | No central registration                     |
| Bluesky    | Use app password from Settings (no OAuth yet)                 | Stored encrypted                            |
| Discord    | Webhook URL from any channel                                  | Simplest integration, no OAuth              |
| Slack      | Incoming Webhook URL or Bot Token                             | Choose one in `credentials`                 |
| Telegram   | @BotFather → bot token + chat ID                              | No OAuth                                    |

Platforms tagged "app review required" mean the platform itself gates
publishing on behalf of arbitrary users. You can still publish to *your own*
account in dev mode.

## 5. Stripe

1. Create products + prices in the Stripe dashboard for `starter`, `pro`,
   `agency`. Copy the price IDs into `.env`.
2. Add a webhook endpoint pointing to `{API_URL}/v1/billing/webhook` listening
   to: `checkout.session.completed`, `customer.subscription.created`,
   `customer.subscription.updated`, `customer.subscription.deleted`.
3. Copy the signing secret into `STRIPE_WEBHOOK_SECRET`.

## 6. Reverse proxy + TLS

Behind any HTTPS-terminating proxy (Caddy, Nginx, Cloudflare). The API serves
plaintext on `:8000`. Ensure your proxy sets `X-Forwarded-Proto`. Example
Caddyfile:

```
api.example.com  { reverse_proxy api:8000 }
app.example.com  { reverse_proxy frontend:3000 }
```

## 7. Health checks

- `GET /health/ready` — liveness (always 200 if process up)
- `GET /health` — readiness (checks DB + Redis, returns `degraded` if either is down)

Wire both to your platform's health probes.

## 8. Background jobs

The worker runs continuously and processes:

| Task              | Cadence       |
|-------------------|---------------|
| dispatch_due_posts| every minute  |
| pull_inbox        | every 5 min   |
| pull_metrics      | every 15 min  |
| recycle_evergreen | hourly        |

Failed publishes are retried with exponential backoff up to 5 attempts.

## 9. Backups

`docker compose exec db pg_dump -U $POSTGRES_USER $POSTGRES_DB > backup.sql`

Encrypted credential blobs are tied to `FERNET_KEY` — back that up
separately and never commit it. Without it, OAuth tokens cannot be decrypted.

## 10. Operational checklist

- [ ] `SECRET_KEY` and `FERNET_KEY` set, rotated quarterly
- [ ] DB backups daily, restore drill tested
- [ ] Stripe webhook secret configured
- [ ] OAuth callback URLs registered for prod domain
- [ ] CORS `ALLOWED_ORIGINS` set to your frontend origin only
- [ ] Reverse proxy enforces HTTPS
- [ ] CI green on `main`
