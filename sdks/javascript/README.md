# `@social-scheduler/sdk`

Official TypeScript / JavaScript client for the Social Scheduler API.

## Install

```bash
npm install @social-scheduler/sdk
```

## Quickstart

```ts
import { SocialScheduler } from "@social-scheduler/sdk";

const sdk = new SocialScheduler({
  baseUrl: "https://api.example.com",
  token: process.env.SOCIAL_API_KEY, // PAT from /settings or a JWT
});

// Schedule a post
await sdk.posts.create({
  body: "Hello world from the SDK",
  targets: [{ account_id: 1, scheduled_at: "2099-01-01T10:00:00Z" }],
});

// Generate a caption
const { text } = await sdk.ai.caption({ topic: "product update", platform: "twitter" });

// Subscribe to webhooks
const sub = await sdk.webhooks.create({
  url: "https://my-app.com/social-hook",
  events: ["post.published", "engagement.received"],
});
console.log("Save this secret:", sub.secret);

// Download an analytics PDF
const pdf = await sdk.reports.analyticsPdf(30);
fs.writeFileSync("report.pdf", Buffer.from(pdf));
```

## Verifying inbound webhooks

The API signs every webhook with `X-Webhook-Signature: sha256=<hex>` using the
secret returned at subscription creation. Verify in your handler:

```ts
import { verifyWebhook } from "@social-scheduler/sdk/webhook";

app.post("/social-hook", express.raw({ type: "*/*" }), (req, res) => {
  const sig = req.header("X-Webhook-Signature");
  if (!verifyWebhook(req.body, sig, process.env.WEBHOOK_SECRET!)) {
    return res.status(401).end();
  }
  const event = JSON.parse(req.body.toString());
  // event = { event: "post.published", org_id: 1, data: { ... }, ts: "..." }
  res.json({ received: true });
});
```

## API surface

| Section | Key methods |
|---------|-------------|
| `auth` | `signup`, `login`, `me`, `forgotPassword`, `resetPassword` |
| `accounts` | `list`, `platforms`, `connect`, `disconnect` |
| `posts` | `list`, `create`, `delete` |
| `calendar` | `feed(start, end)` |
| `analytics` | `summary(days)` |
| `webhooks` | `events`, `list`, `create`, `delete`, `deliveries` |
| `ai` | `caption`, `rewrite`, `hashtags` |
| `reports` | `analyticsPdf(days)` (returns ArrayBuffer) |

Errors throw `APIError` with `status` and `detail` fields.

## License

MIT.
