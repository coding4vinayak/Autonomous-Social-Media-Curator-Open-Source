"use client";
import { useState } from "react";
import useSWR from "swr";

import { api } from "../../../lib/api";

export default function Inbox() {
  const [tab, setTab] = useState<"open" | "closed">("open");
  const { data, mutate } = useSWR(`/inbox/?handled=${tab}`, api);

  const reply = async (id: number) => {
    const body = prompt("Reply with:");
    if (!body) return;
    await api(`/inbox/${id}/reply`, { method: "POST", body: JSON.stringify({ body }) });
    mutate();
  };

  const close = async (id: number) => {
    await api(`/inbox/${id}/close`, { method: "POST" });
    mutate();
  };

  return (
    <div className="space-y-3">
      <h2 className="text-2xl font-semibold">Inbox</h2>
      <div className="flex gap-2">
        {(["open", "closed"] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`rounded-full border px-3 py-1 text-sm ${
              tab === t ? "bg-slate-900 text-white" : "bg-white"
            }`}
          >
            {t}
          </button>
        ))}
      </div>
      {(data || []).length === 0 && (
        <p className="text-sm text-slate-500">Nothing here. Mentions and replies will land here.</p>
      )}
      {(data || []).map((e: any) => (
        <div key={e.id} className="rounded border bg-white p-3">
          <div className="text-xs text-slate-500">
            {e.kind} · @{e.author_handle} · {e.sentiment}
          </div>
          <div className="text-sm">{e.body}</div>
          {tab === "open" && (
            <div className="mt-2 flex gap-2">
              <button onClick={() => reply(e.id)} className="rounded border px-2 py-1 text-xs">
                Reply
              </button>
              <button onClick={() => close(e.id)} className="rounded border px-2 py-1 text-xs">
                Close
              </button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
