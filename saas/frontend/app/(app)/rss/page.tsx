"use client";
import { useState } from "react";
import useSWR from "swr";

import { api } from "../../../lib/api";

export default function RSS() {
  const { data: feeds, mutate } = useSWR("/rss/", api);
  const { data: accounts } = useSWR("/accounts/", api);
  const [url, setUrl] = useState("");
  const [name, setName] = useState("");
  const [picked, setPicked] = useState<number[]>([]);
  const [requireApproval, setRequireApproval] = useState(true);
  const [tmpl, setTmpl] = useState("{title}\n\n{link}");

  const create = async () => {
    await api("/rss/", {
      method: "POST",
      body: JSON.stringify({
        url,
        name,
        target_account_ids: picked,
        template: tmpl,
        require_approval: requireApproval,
      }),
    });
    setUrl("");
    setName("");
    setPicked([]);
    mutate();
  };

  const remove = async (id: number) => {
    if (!confirm("Delete feed?")) return;
    await api(`/rss/${id}`, { method: "DELETE" });
    mutate();
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">RSS auto-poster</h2>

      <section className="rounded border bg-white p-4 space-y-2">
        <h3 className="font-medium">New feed</h3>
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://example.com/feed.xml"
          className="w-full rounded border p-2"
        />
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Friendly name"
          className="w-full rounded border p-2"
        />
        <div>
          <p className="mb-1 text-sm font-medium">Post to:</p>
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
        <textarea
          value={tmpl}
          onChange={(e) => setTmpl(e.target.value)}
          rows={2}
          className="w-full rounded border p-2 font-mono text-sm"
          placeholder="{title} {link} {summary}"
        />
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={requireApproval}
            onChange={(e) => setRequireApproval(e.target.checked)}
          />
          Require approval before posting
        </label>
        <button
          onClick={create}
          disabled={!url || !picked.length}
          className="rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
        >
          Subscribe
        </button>
      </section>

      <section>
        <ul className="space-y-1">
          {(feeds || []).map((f: any) => (
            <li
              key={f.id}
              className="flex items-center justify-between rounded border bg-white p-3 text-sm"
            >
              <div>
                <div className="font-medium">{f.name || f.url}</div>
                <div className="text-xs text-slate-500">
                  {f.url} · last polled {f.last_polled_at || "never"}
                </div>
              </div>
              <button onClick={() => remove(f.id)} className="text-xs text-red-600">
                Delete
              </button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
