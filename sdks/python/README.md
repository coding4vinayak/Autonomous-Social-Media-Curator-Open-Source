# `social-scheduler`

Official Python SDK for the Social Scheduler API.

## Install

```bash
pip install social-scheduler
```

## Quickstart

```python
from social_scheduler import SocialScheduler

with SocialScheduler(base_url="https://api.example.com", token="sk_xxx") as sdk:
    sdk.posts.create(
        body="Hello from Python",
        targets=[{"account_id": 1, "scheduled_at": "2099-01-01T10:00:00Z"}],
    )

    rows = sdk.analytics.summary(days=30)
    for row in rows:
        print(row["platform"], row["impressions"])

    sub = sdk.webhooks.create(
        url="https://my-app.com/social-hook",
        events=["post.published"],
    )
    print("Webhook secret (store securely):", sub["secret"])

    pdf = sdk.reports.analytics_pdf(days=30)
    open("report.pdf", "wb").write(pdf)
```

## Verifying inbound webhooks

```python
from fastapi import FastAPI, Header, HTTPException, Request
from social_scheduler import verify_webhook

app = FastAPI()
SECRET = "..."  # the secret returned by sdk.webhooks.create()

@app.post("/social-hook")
async def hook(request: Request, x_webhook_signature: str = Header(default="")):
    body = await request.body()
    if not verify_webhook(body, x_webhook_signature, SECRET):
        raise HTTPException(401, "bad signature")
    event = await request.json()
    # event = {"event": "post.published", "org_id": 1, "data": {...}, "ts": "..."}
    return {"received": True}
```

## API surface

| Section | Key methods |
|---------|-------------|
| `auth` | `signup`, `login`, `me`, `forgot_password`, `reset_password` |
| `accounts` | `list`, `platforms`, `connect`, `disconnect` |
| `posts` | `list`, `create`, `delete` |
| `calendar` | `feed(start, end)` |
| `analytics` | `summary(days)` |
| `webhooks` | `events`, `list`, `create`, `delete`, `deliveries` |
| `ai` | `caption`, `rewrite`, `hashtags` |
| `reports` | `analytics_pdf(days)` (returns `bytes`) |

Errors raise `APIError` with `status` and `detail` attributes.

## License

MIT.
