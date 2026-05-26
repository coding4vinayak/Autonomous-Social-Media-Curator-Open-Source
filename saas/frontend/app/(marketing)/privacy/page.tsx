export default function Privacy() {
  return (
    <article className="prose mx-auto max-w-3xl py-8">
      <h1>Privacy Policy</h1>
      <p className="text-sm text-slate-500">
        Last updated: 2026-05-26. This template is a starting point — replace with your
        own legal copy reviewed by counsel before going live.
      </p>

      <h2>1. What we collect</h2>
      <p>
        Account data (email, name), workspace data (organisation name, billing details),
        and content you create. When you connect a social network, we store the OAuth
        tokens encrypted at rest using Fernet.
      </p>

      <h2>2. How we use it</h2>
      <p>
        Solely to deliver the service: scheduling posts, fetching metrics, sending
        notifications, supporting you. We do not sell or rent your data.
      </p>

      <h2>3. Subprocessors</h2>
      <p>
        Database hosting, Redis hosting, email delivery (Resend / SMTP), Stripe for
        billing, and the social networks you choose to connect. Each network has its
        own privacy policy.
      </p>

      <h2>4. Data retention</h2>
      <p>
        Active workspace data is retained while your account is active. Audit logs are
        kept for 12 months. On account deletion all PII is removed within 30 days.
      </p>

      <h2>5. Your rights</h2>
      <p>
        Access, export, or delete your data at any time from your workspace settings,
        or by emailing privacy@example.com.
      </p>
    </article>
  );
}
