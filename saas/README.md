# Social SaaS — multi-platform engagement scheduler

A self-hostable, open-source SaaS that pulls in the strongest features from
Buffer, Hootsuite, Later, Sprout Social, MeetEdgar, Postiz/Publer, Tweet Hunter
and FeedHive into one product. Built on top of the existing AI curator agents
in `social_media_bot/`.

## Feature map (what it inherits from whom)

| Feature                      | Inspired by      | Status |
|------------------------------|------------------|--------|
| Per-account queues + slots   | Buffer           | scaffolded |
| Visual calendar              | Later            | scaffolded |
| Unified inbox                | Hootsuite        | scaffolded |
| Approval workflows           | Sprout Social    | scaffolded |
| Deep analytics               | Sprout Social    | scaffolded |
| Best-time-to-post            | Sprout Social    | service stub |
| Evergreen recycling          | MeetEdgar        | service + cron |
| AI captions / rewrite / hooks| Tweet Hunter, FeedHive | service stub |
| Multi-platform fan-out       | Postiz / Publer  | adapter registry |
| Generic outbound webhook     | Zapier-style     | implemented |
| Stripe subscriptions         | every SaaS       | scaffolded |
| Multi-tenant orgs + roles    | every SaaS       | implemented |

## Platforms (15 adapters, one interface)

`twitter, linkedin, facebook, instagram, threads, tiktok, youtube, pinterest,
reddit, mastodon, bluesky, discord, slack, telegram, webhook`

The `webhook` adapter is the escape hatch — point it at Zapier / Make / n8n /
custom HTTP and you reach any of the long-tail "100s" of niche networks
without writing new code. New first-class adapters drop into
`backend/app/platforms/<name>.py` and auto-register.

## Architecture

```
saas/
  backend/
    app/
      api/v1/      FastAPI routers (auth, posts, calendar, queue, inbox, …)
      models/      SQLAlchemy ORM (multi-tenant via org_id)
      platforms/   Pluggable adapters (BaseAdapter contract)
      services/    AI, approvals, recycling business logic
      workers/     Celery app + beat tasks
  frontend/        Next.js 14 + Tailwind UI
  docker-compose.yml
  .env.example
```

Stack: **FastAPI · SQLAlchemy 2 · Postgres · Celery · Redis · Stripe ·
Next.js · Tailwind**.

## Running locally

```bash
cd saas
cp .env.example .env
docker compose up --build
```

- API: <http://localhost:8000/docs>
- Web: <http://localhost:3000>

## Roadmap (next slices)

1. Real OAuth flows for the top 5 networks.
2. Alembic migrations + production-hardened encryption for `credentials`.
3. RBAC enforcement across routes.
4. Wire the `social_media_bot` CrewAI curator into `services/ai.py`.
5. Calendar drag-and-drop, link-in-bio builder, hashtag research.
6. White-label / agency mode (sub-accounts, branded reports).
