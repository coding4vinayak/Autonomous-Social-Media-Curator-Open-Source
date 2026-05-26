"use client";
import useSWR from "swr";

import { api } from "../../../lib/api";

export default function Approvals() {
  const { data, mutate } = useSWR("/approvals/", api);

  const decide = async (id: number, decision: "approved" | "rejected") => {
    const comment = prompt(`Optional comment for ${decision}:`) ?? "";
    await api(`/approvals/${id}`, {
      method: "POST",
      body: JSON.stringify({ decision, comment }),
    });
    mutate();
  };

  return (
    <div className="space-y-3">
      <h2 className="text-2xl font-semibold">Pending approvals</h2>
      {(data || []).length === 0 && <p className="text-sm text-slate-500">All clear.</p>}
      {(data || []).map((a: any) => (
        <div key={a.id} className="rounded border bg-white p-3">
          <div className="text-xs text-slate-500">
            #{a.id} · post {a.post_id}
          </div>
          <div className="mt-2 flex gap-2">
            <button
              onClick={() => decide(a.id, "approved")}
              className="rounded bg-emerald-600 px-3 py-1 text-sm text-white"
            >
              Approve
            </button>
            <button
              onClick={() => decide(a.id, "rejected")}
              className="rounded bg-red-600 px-3 py-1 text-sm text-white"
            >
              Reject
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
