# Social SaaS — multi-platform engagement scheduler

A self-hostable, open-source SaaS that pulls in the strongest features from
Buffer, Hootsuite, Later, Sprout Social, MeetEdgar, Postiz/Publer and Tweet
Hunter into one product. Built on FastAPI + Celery + Next.js 14.

## Status

Production-hardened scaffold: encrypted credentials, migrations, RBAC, tests,
CI, prod Docker, full UI. Real adapters for the platforms that don't gate
publishing behind app review; clearly-marked stubs for the ones that do.

## Feature map

| Feature                        | Inspired by   | Status |
|--------------------------------|---------------|--------|
| Per-account queues + slots     | Buffer        | implemented |
| Visual calendar (FullCalendar) | Later         | implemented |
| Unified inbox                  | Hootsuite     | implemented |
| Approval workflow + RBAC       | Sprout Social | implemented |
| Deep analytics + charts        | Sprout Social | implemented |
| Best-time-to-post              | Sprout Social | implemented (data-driven, fallback heuristic) |
| Evergreen recycling            | MeetEdgar     | implemented (hourly cron) |
| AI captions / rewrite / hashtags | Tweet Hunter, FeedHive | OpenAI-backed |
| Multi-platform fan-out         | Postiz/Publer | implemented (15 adapters) |
| Generic outbound webhook       | Zapier-style  | implemented |
| Stripe Checkout + signed webhooks | every SaaS | implemented |
| Multi-tenant orgs + 5 roles    | every SaaS    | implemented |
| Append-only audit log          | enterprise    | implemented |
| Encrypted credentials at rest  | Fernet        | implemented |
| Rate limiting                  | slowapi       | implemented |
| Structured JSON logs + req IDs | observability | implemented |

## Platforms (15 adapters, one interface)

**Fully working** (no platform review required for posting to your own account):
`mastodon`, `bluesky`, `discord`, `slack`, `telegram`, `webhook`,
`reddit`, `twitter` (with X dev account), `linkedin` (with dev app),
`facebook` (page posting with dev token).

**Real code, gated by platform review for arbitrary users:**
`instagram`, `threads`, `tiktok`, `youtube`, `pinterest`.

The `webhook` adapter is the escape hatch — point it at Zapier / Make / n8n
to reach the long tail of niche networks.

## Architecture

```
saas/
  backend/
    app/
      api/v1/        FastAPI routers (auth, posts, calendar, queue, inbox,
                     analytics, ai, billing, webhooks, approvals, oauth)
      models/        SQLAlchemy ORM (multi-tenant via org_id)
      platforms/     Pluggable adapters (BaseAdapter contract + 15 impls)
      services/      AI, approvals, recycling, billing, OAuth, audit
      workers/       Celery app + scheduled tasks (publish, metrics, inbox)
      crypto.py      Fernet encryption for at-rest secrets
      middleware.py  Request IDs, security headers
    alembic/         Database migrations
    tests/           Pytest suite (auth, posts, RBAC, recycling, crypto)
    Dockerfile       Multi-stage prod image (gunicorn + uvicorn workers)
  frontend/          Next.js 14 + Tailwind + FullCalendar + Recharts
  docker-compose.yml          dev stack
  docker-compose.prod.yml     prod stack with healthchecks
  .env.example
  DEPLOY.md
  README.md
```

## Stack

**Backend:** FastAPI, SQLAlchemy 2, Postgres, Alembic, Celery, Redis,
slowapi, cryptography (Fernet), Stripe, OpenAI, gunicorn + uvicorn workers.

**Frontend:** Next.js 14 (App Router, route groups), Tailwind,
SWR, FullCalendar, Recharts.

**Infra:** Docker Compose (dev + prod), GitHub Actions CI (lint + tests +
build for both backend and frontend), multi-stage Dockerfiles, healthchecks.

## Local dev

```bash
cp .env.example .env
docker compose up --build
```

- API: <http://localhost:8000/docs>
- Web: <http://localhost:3000>

Sign up at `/signup` to create your first workspace.

## Testing

```bash
cd saas/backend && pytest
cd saas/frontend && npm run type-check && npm run build
```

CI runs both on every PR.

## Deploying to production

See [DEPLOY.md](./DEPLOY.md) for the full operational checklist.
