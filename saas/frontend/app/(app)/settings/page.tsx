"use client";
import { useState } from "react";
import useSWR from "swr";

import { api, apiTyped, APIError } from "../../../lib/api";

export default function Settings() {
  const { data: org, mutate } = useSWR("/orgs/me", api);
  const { data: keys, mutate: mutateKeys } = useSWR("/api-keys/", api);
  const [keyName, setKeyName] = useState("");
  const [newKey, setNewKey] = useState<string | null>(null);
  const [name, setName] = useState("");
  const [color, setColor] = useState("");
  const [logo, setLogo] = useState("");
  const [err, setErr] = useState("");

  const save = async () => {
    setErr("");
    try {
      await api("/orgs/me", {
        method: "PATCH",
        body: JSON.stringify({
          name: name || undefined,
          brand_color: color || undefined,
          brand_logo_url: logo || undefined,
        }),
      });
      setName("");
      setColor("");
      setLogo("");
      mutate();
    } catch (e: any) {
      setErr(e instanceof APIError ? e.detail : String(e));
    }
  };

  const createKey = async () => {
    if (!keyName) return;
    const r = await apiTyped<{ key: string }>("/api-keys/", {
      method: "POST",
      body: JSON.stringify({ name: keyName }),
    });
    setNewKey(r.key);
    setKeyName("");
    mutateKeys();
  };

  const revoke = async (id: number) => {
    if (!confirm("Revoke key?")) return;
    await api(`/api-keys/${id}`, { method: "DELETE" });
    mutateKeys();
  };

  return (
    <div className="space-y-8">
      <section>
        <h2 className="mb-4 text-2xl font-semibold">Workspace</h2>
        <div className="space-y-3 rounded border bg-white p-4">
          <div className="text-sm">
            Current: <strong>{org?.name}</strong> · plan {org?.plan}
          </div>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder={`Rename workspace (current: ${org?.name || ""})`}
            className="w-full rounded border p-2"
          />
          <input
            value={logo}
            onChange={(e) => setLogo(e.target.value)}
            placeholder="Brand logo URL"
            className="w-full rounded border p-2"
          />
          <input
            value={color}
            onChange={(e) => setColor(e.target.value)}
            placeholder="Brand color (#0f172a)"
            className="w-full rounded border p-2"
          />
          <button onClick={save} className="rounded bg-slate-900 px-3 py-2 text-white">
            Save
          </button>
          {err && <p className="text-sm text-red-600">{err}</p>}
        </div>
      </section>

      <section>
        <h2 className="mb-4 text-2xl font-semibold">API keys</h2>
        <div className="space-y-2 rounded border bg-white p-4">
          <div className="flex gap-2">
            <input
              value={keyName}
              onChange={(e) => setKeyName(e.target.value)}
              placeholder="Key name"
              className="flex-1 rounded border p-2"
            />
            <button
              onClick={createKey}
              disabled={!keyName}
              className="rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
            >
              Generate
            </button>
          </div>
          {newKey && (
            <div className="rounded bg-emerald-50 p-3 text-sm text-emerald-900">
              Copy this key now — it won&apos;t be shown again:
              <pre className="mt-1 select-all rounded bg-white p-2 text-xs">{newKey}</pre>
            </div>
          )}
          <ul className="space-y-1">
            {(keys || []).map((k: any) => (
              <li
                key={k.id}
                className="flex items-center justify-between rounded border p-2 text-sm"
              >
                <span>
                  {k.name} <span className="text-xs text-slate-500">· …{k.last_four}</span>
                </span>
                <button onClick={() => revoke(k.id)} className="text-xs text-red-600">
                  Revoke
                </button>
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}
