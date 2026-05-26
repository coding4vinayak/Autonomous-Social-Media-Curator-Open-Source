import Link from "next/link";

const PLANS = [
  {
    name: "Free",
    price: "$0",
    desc: "Self-host, kick the tires",
    features: ["1 user", "2 social accounts", "Manual posting", "Open-source forever"],
  },
  {
    name: "Starter",
    price: "$19/mo",
    desc: "Solo creators",
    features: ["1 user", "5 channels", "AI caption assist", "Queue + recycling"],
  },
  {
    name: "Pro",
    price: "$49/mo",
    desc: "Small teams",
    features: ["5 users", "25 channels", "Approvals", "Full AI", "Inbox + analytics"],
  },
  {
    name: "Agency",
    price: "$199/mo",
    desc: "Multi-client agencies",
    features: ["Unlimited users", "Unlimited channels", "White-label", "Sub-workspaces"],
  },
];

export default function Pricing() {
  return (
    <div className="space-y-8 py-8">
      <h1 className="text-center text-4xl font-bold">Pricing</h1>
      <p className="text-center text-slate-600">All paid plans 14-day free trial. Cancel anytime.</p>

      <div className="grid gap-4 md:grid-cols-4">
        {PLANS.map((p) => (
          <div key={p.name} className="rounded border bg-white p-5">
            <h2 className="text-lg font-semibold">{p.name}</h2>
            <div className="my-3 text-3xl font-bold">{p.price}</div>
            <p className="text-sm text-slate-500">{p.desc}</p>
            <ul className="my-4 space-y-1 text-sm">
              {p.features.map((f) => (
                <li key={f}>· {f}</li>
              ))}
            </ul>
            <Link
              href="/signup"
              className="block rounded bg-slate-900 py-2 text-center text-white"
            >
              Start
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
