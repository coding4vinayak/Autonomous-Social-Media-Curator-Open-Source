"use client";
import { useState } from "react";
import useSWR from "swr";

import { api, apiTyped, APIError } from "../../../lib/api";

export default function Webhooks() {
  const { data: subs, mutate } = useSWR("/webhook-subs/", api);
  const { data: events } = useSWR("/webhook-subs/events", api);
  const [url, setUrl] = useState("");
  const [picked, setPicked] = useState<string[]>(["*"]);
  const [description, setDescription] = useState("");
  const [newSecret, setNewSecret] = useState<string | null>(null);
  const [err, setErr] = useState("");

  const create = async () => {
    setErr("");
    try {
      const r = await apiTyped<{ secret: string }>("/webhook-subs/", {
        method: "POST",
        body: JSON.stringify({ url, events: picked, description }),
      });
      setNewSecret(r.secret);
      setUrl("");
      setDescription("");
      mutate();
    } catch (e: any) {
      setErr(e instanceof APIError ? e.detail : String(e));
    }
  };

  const remove = async (id: number) => {
    if (!confirm("Delete webhook?")) return;
    await api(`/webhook-subs/${id}`, { method: "DELETE" });
    mutate();
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Webhooks</h2>
      <p className="text-sm text-slate-600">
        Subscribe an HTTP endpoint to outbound events. Each delivery is signed with
        HMAC-SHA256 in <code>X-Webhook-Signature</code>; verify it with the secret
        we return on creation.
      </p>

      <section className="space-y-2 rounded border bg-white p-4">
        <h3 className="font-medium">New subscription</h3>
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://your-app.com/social-hook"
          className="w-full rounded border p-2"
        />
        <input
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Description (optional)"
          className="w-full rounded border p-2"
        />
        <div className="flex flex-wrap gap-2">
          {(events || []).map((evt: string) => {
            const on = picked.includes(evt);
            return (
              <button
                key={evt}
                onClick={() =>
                  setPicked(on ? picked.filter((x) => x !== evt) : [...picked, evt])
                }
                className={`rounded-full border px-3 py-1 text-xs ${
                  on ? "bg-slate-900 text-white" : "bg-white"
                }`}
              >
                {evt}
              </button>
            );
          })}
        </div>
        <button
          onClick={create}
          disabled={!url || !picked.length}
          className="rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
        >
          Subscribe
        </button>
        {newSecret && (
          <div className="rounded bg-emerald-50 p-3 text-sm text-emerald-900">
            <strong>Secret (shown once — copy it now):</strong>
            <pre className="mt-1 select-all rounded bg-white p-2 text-xs">{newSecret}</pre>
            <button
              onClick={() => setNewSecret(null)}
              className="mt-2 rounded border px-2 py-1 text-xs"
            >
              Got it
            </button>
          </div>
        )}
        {err && <p className="text-sm text-red-600">{err}</p>}
      </section>

      <section>
        <ul className="space-y-1">
          {(subs || []).map((s: any) => (
            <li
              key={s.id}
              className="flex items-center justify-between rounded border bg-white p-2 text-sm"
            >
              <div className="flex-1">
                <div className="font-medium">{s.url}</div>
                <div className="text-xs text-slate-500">{s.events}</div>
              </div>
              <button onClick={() => remove(s.id)} className="text-xs text-red-600">
                Delete
              </button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
