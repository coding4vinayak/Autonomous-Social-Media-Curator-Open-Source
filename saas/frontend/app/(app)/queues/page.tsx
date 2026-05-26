"use client";
import { useState } from "react";
import useSWR from "swr";

import { api } from "../../../lib/api";

const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export default function Queues() {
  const { data: queues, mutate } = useSWR("/queues/", api);
  const { data: accounts } = useSWR("/accounts/", api);
  const [accountId, setAccountId] = useState<number | "">("");
  const [name, setName] = useState("Default");
  const [tz, setTz] = useState("UTC");
  const [slots, setSlots] = useState<{ weekday: number; at: string }[]>([
    { weekday: 0, at: "09:00" },
  ]);

  const create = async () => {
    if (!accountId) return;
    await api("/queues/", {
      method: "POST",
      body: JSON.stringify({
        account_id: accountId,
        name,
        timezone: tz,
        slots: slots.map((s) => ({ weekday: s.weekday, at: s.at })),
      }),
    });
    mutate();
  };

  const removeQueue = async (id: number) => {
    if (!confirm("Delete queue?")) return;
    await api(`/queues/${id}`, { method: "DELETE" });
    mutate();
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Queues</h2>

      <section className="rounded border bg-white p-4">
        <h3 className="mb-3 font-medium">New queue</h3>
        <div className="grid gap-2 md:grid-cols-3">
          <select
            value={accountId}
            onChange={(e) => setAccountId(e.target.value ? Number(e.target.value) : "")}
            className="rounded border p-2"
          >
            <option value="">Pick account…</option>
            {(accounts || []).map((a: any) => (
              <option key={a.id} value={a.id}>
                {a.platform} · @{a.handle}
              </option>
            ))}
          </select>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="rounded border p-2"
          />
          <input value={tz} onChange={(e) => setTz(e.target.value)} className="rounded border p-2" />
        </div>

        <div className="mt-3 space-y-2">
          {slots.map((s, i) => (
            <div key={i} className="flex gap-2">
              <select
                value={s.weekday}
                onChange={(e) => {
                  const c = [...slots];
                  c[i].weekday = Number(e.target.value);
                  setSlots(c);
                }}
                className="rounded border p-1 text-sm"
              >
                {DAYS.map((d, idx) => (
                  <option key={idx} value={idx}>
                    {d}
                  </option>
                ))}
              </select>
              <input
                type="time"
                value={s.at}
                onChange={(e) => {
                  const c = [...slots];
                  c[i].at = e.target.value;
                  setSlots(c);
                }}
                className="rounded border p-1 text-sm"
              />
              <button
                onClick={() => setSlots(slots.filter((_, j) => j !== i))}
                className="text-sm text-red-600"
              >
                ×
              </button>
            </div>
          ))}
          <button
            onClick={() => setSlots([...slots, { weekday: 0, at: "09:00" }])}
            className="rounded border px-2 py-1 text-xs"
          >
            + slot
          </button>
        </div>

        <button
          onClick={create}
          disabled={!accountId}
          className="mt-3 rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
        >
          Create queue
        </button>
      </section>

      <section className="space-y-2">
        {(queues || []).map((q: any) => (
          <div key={q.id} className="rounded border bg-white p-3">
            <div className="flex items-center justify-between">
              <div className="font-medium">
                {q.name} <span className="text-xs text-slate-500">· {q.timezone}</span>
              </div>
              <button onClick={() => removeQueue(q.id)} className="text-xs text-red-600">
                Delete
              </button>
            </div>
            <div className="mt-1 text-xs text-slate-600">
              {q.slots.map((s: any) => `${DAYS[s.weekday]} ${s.at}`).join(" · ") || "No slots yet"}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
