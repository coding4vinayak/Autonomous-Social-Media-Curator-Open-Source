"use client";
import { useState } from "react";
import useSWR from "swr";
import { api } from "../../lib/api";

export default function Compose() {
  const { data: accounts } = useSWR("/accounts/", api);
  const [body, setBody] = useState("");
  const [picked, setPicked] = useState<number[]>([]);
  const [when, setWhen] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  const submit = async () => {
    setBusy(true);
    setMsg("");
    try {
      await api("/posts/", {
        method: "POST",
        body: JSON.stringify({
          body,
          targets: picked.map((id) => ({
            account_id: id,
            scheduled_at: when || null,
          })),
        }),
      });
      setMsg("Scheduled.");
      setBody("");
      setPicked([]);
    } catch (e: any) {
      setMsg(e.message);
    }
    setBusy(false);
  };

  const aiCaption = async () => {
    const r = await api<{ text: string }>("/ai/caption", {
      method: "POST",
      body: JSON.stringify({ topic: body || "product update", platform: "twitter" }),
    });
    setBody(r.text);
  };

  return (
    <div className="max-w-2xl space-y-4">
      <h2 className="text-2xl font-semibold">Compose</h2>

      <textarea
        value={body}
        onChange={(e) => setBody(e.target.value)}
        rows={6}
        className="w-full rounded border p-3"
        placeholder="What's the message?"
      />

      <button onClick={aiCaption} className="rounded border px-3 py-1 text-sm">
        Generate with AI
      </button>

      <div>
        <h3 className="mb-2 text-sm font-medium">Send to</h3>
        <div className="flex flex-wrap gap-2">
          {(accounts || []).map((a: any) => {
            const on = picked.includes(a.id);
            return (
              <button
                key={a.id}
                onClick={() =>
                  setPicked(on ? picked.filter((x) => x !== a.id) : [...picked, a.id])
                }
                className={`rounded-full border px-3 py-1 text-sm ${
                  on ? "bg-slate-900 text-white" : "bg-white"
                }`}
              >
                {a.platform} · @{a.handle}
              </button>
            );
          })}
        </div>
      </div>

      <input
        type="datetime-local"
        value={when}
        onChange={(e) => setWhen(e.target.value)}
        className="rounded border p-2"
      />

      <button
        onClick={submit}
        disabled={busy || !body || !picked.length}
        className="rounded bg-slate-900 px-4 py-2 text-white disabled:opacity-50"
      >
        {when ? "Schedule" : "Add to queue"}
      </button>

      {msg && <p className="text-sm text-slate-600">{msg}</p>}
    </div>
  );
}
