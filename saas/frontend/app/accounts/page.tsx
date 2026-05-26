"use client";
import { useState } from "react";
import useSWR from "swr";
import { api } from "../../lib/api";

export default function Accounts() {
  const { data: accounts, mutate } = useSWR("/accounts/", api);
  const { data: platforms } = useSWR("/accounts/platforms", api);
  const [platform, setPlatform] = useState("twitter");
  const [handle, setHandle] = useState("");

  const connect = async () => {
    await api("/accounts/", {
      method: "POST",
      body: JSON.stringify({ platform, handle, credentials: {} }),
    });
    setHandle("");
    mutate();
  };

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-semibold">Accounts</h2>

      <div className="rounded border bg-white p-4">
        <h3 className="mb-2 font-medium">Connect new</h3>
        <div className="flex gap-2">
          <select
            value={platform}
            onChange={(e) => setPlatform(e.target.value)}
            className="rounded border p-2"
          >
            {(platforms || []).map((p: any) => (
              <option key={p.key} value={p.key}>
                {p.name}
              </option>
            ))}
          </select>
          <input
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            placeholder="@handle"
            className="flex-1 rounded border p-2"
          />
          <button
            onClick={connect}
            className="rounded bg-slate-900 px-3 text-white"
          >
            Connect
          </button>
        </div>
      </div>

      <ul className="space-y-1">
        {(accounts || []).map((a: any) => (
          <li
            key={a.id}
            className="flex items-center justify-between rounded border bg-white p-2 text-sm"
          >
            <span>
              {a.platform} · @{a.handle}
            </span>
            <span className="text-xs text-slate-500">{a.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
