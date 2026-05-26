"use client";
import useSWR from "swr";

import { api, apiTyped, APIError } from "../../../lib/api";

const PLANS = [
  { key: "starter", name: "Starter", price: "$19/mo", desc: "5 channels, 1 user, basic AI" },
  { key: "pro", name: "Pro", price: "$49/mo", desc: "25 channels, 5 users, full AI, recycling" },
  { key: "agency", name: "Agency", price: "$199/mo", desc: "Unlimited, white-label, sub-orgs" },
];

export default function Billing() {
  const { data: sub } = useSWR("/billing/me", api);

  const checkout = async (plan: string) => {
    try {
      const r = await apiTyped<{ checkout_url: string }>("/billing/checkout", {
        method: "POST",
        body: JSON.stringify({ plan }),
      });
      window.location.href = r.checkout_url;
    } catch (e) {
      alert(e instanceof APIError ? e.detail : String(e));
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Billing</h2>

      <div className="rounded border bg-white p-4">
        <div className="text-sm">
          Current plan: <strong>{sub?.plan || "free"}</strong> ({sub?.status || "active"})
        </div>
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        {PLANS.map((p) => (
          <div key={p.key} className="rounded border bg-white p-4">
            <h3 className="font-semibold">{p.name}</h3>
            <p className="text-2xl font-bold">{p.price}</p>
            <p className="mt-1 text-sm text-slate-600">{p.desc}</p>
            <button
              onClick={() => checkout(p.key)}
              className="mt-3 w-full rounded bg-slate-900 py-2 text-white"
            >
              {sub?.plan === p.key ? "Manage" : "Choose"}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
