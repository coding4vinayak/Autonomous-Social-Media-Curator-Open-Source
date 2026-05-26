"use client";
import useSWR from "swr";
import { api } from "../../lib/api";

export default function Inbox() {
  const { data, mutate } = useSWR("/inbox/", api);

  const reply = async (id: number) => {
    const body = prompt("Reply with:");
    if (!body) return;
    await api(`/inbox/${id}/reply`, { method: "POST", body: JSON.stringify({ body }) });
    mutate();
  };

  return (
    <div className="space-y-3">
      <h2 className="text-2xl font-semibold">Inbox</h2>
      {(data || []).map((e: any) => (
        <div key={e.id} className="rounded border bg-white p-3">
          <div className="text-xs text-slate-500">
            {e.kind} · @{e.author_handle} · {e.sentiment}
          </div>
          <div className="text-sm">{e.body}</div>
          <button
            onClick={() => reply(e.id)}
            className="mt-2 rounded border px-2 py-1 text-xs"
          >
            Reply
          </button>
        </div>
      ))}
    </div>
  );
}
