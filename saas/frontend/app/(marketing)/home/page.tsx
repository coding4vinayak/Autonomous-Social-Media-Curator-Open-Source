import Link from "next/link";

const FEATURES = [
  ["Multi-platform", "Publish to 15+ networks: X, LinkedIn, Facebook, Instagram, Threads, TikTok, YouTube, Pinterest, Reddit, Mastodon, Bluesky, Discord, Slack, Telegram — plus a generic webhook for everything else."],
  ["Visual calendar", "Drag through your schedule with a Later-style monthly/weekly view."],
  ["Unified inbox", "Mentions, replies, and DMs from every connected account in one place."],
  ["AI assist", "Generate captions, rewrite per-platform, suggest hashtags, find best-time-to-post."],
  ["Approvals & teams", "Five-tier RBAC, invite teammates, route drafts through approvers."],
  ["Recycling & RSS", "Evergreen content auto-recycles. RSS feeds become posts automatically."],
  ["Link in bio", "Free hosted Linktree-style page per workspace, with click tracking."],
  ["Encrypted at rest", "OAuth tokens stored Fernet-encrypted, audit log on every action."],
];

export default function Home() {
  return (
    <div className="space-y-16">
      <section className="py-16 text-center">
        <h1 className="text-5xl font-bold tracking-tight">
          One scheduler. Every network.
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-slate-600">
          Open-source SaaS that combines the best of Buffer, Hootsuite, Later, Sprout
          and MeetEdgar. Self-host or run managed.
        </p>
        <div className="mt-8 flex justify-center gap-3">
          <Link
            href="/signup"
            className="rounded bg-slate-900 px-5 py-3 text-white"
          >
            Start for free
          </Link>
          <Link
            href="/pricing"
            className="rounded border px-5 py-3"
          >
            See pricing
          </Link>
        </div>
      </section>

      <section className="grid gap-6 md:grid-cols-2">
        {FEATURES.map(([title, body]) => (
          <div key={title} className="rounded border bg-white p-5">
            <h3 className="font-semibold">{title}</h3>
            <p className="mt-1 text-sm text-slate-600">{body}</p>
          </div>
        ))}
      </section>

      <section className="rounded border bg-white p-8 text-center">
        <h2 className="text-2xl font-bold">Self-hostable from day one</h2>
        <p className="mx-auto mt-2 max-w-xl text-sm text-slate-600">
          Docker Compose. Postgres + Redis. Bring your own keys. No lock-in.
        </p>
        <Link
          href="/signup"
          className="mt-6 inline-block rounded bg-slate-900 px-5 py-3 text-white"
        >
          Get started
        </Link>
      </section>
    </div>
  );
}
