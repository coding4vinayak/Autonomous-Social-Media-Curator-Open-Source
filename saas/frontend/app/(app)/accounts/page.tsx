"use client";
import { useState } from "react";
import useSWR from "swr";

import { api } from "../../../lib/api";

export default function Accounts() {
  const { data: accounts, mutate } = useSWR("/accounts/", api);
  const { data: platforms } = useSWR("/accounts/platforms", api);
  const [platform, setPlatform] = useState("webhook");
  const [handle, setHandle] = useState("");
  const [credsJson, setCredsJson] = useState("{}");
  const [err, setErr] = useState("");

  const connect = async () => {
    setErr("");
    let credentials: any = {};
    try {
      credentials = JSON.parse(credsJson || "{}");
    } catch (e: any) {
      setErr("Credentials must be valid JSON");
      return;
    }
    try {
      await api("/accounts/", {
        method: "POST",
        body: JSON.stringify({ platform, handle, credentials }),
      });
      setHandle("");
      setCredsJson("{}");
      mutate();
    } catch (e: any) {
      setErr(e.detail || String(e));
    }
  };

  const disconnect = async (id: number) => {
    if (!confirm("Disconnect account?")) return;
    await api(`/accounts/${id}`, { method: "DELETE" });
    mutate();
  };

  const startOAuth = (p: string) => {
    const token = localStorage.getItem("token") || "";
    const url =
      (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000") +
      `/v1/oauth/${p}/start`;
    // FastAPI route requires Authorization header; for OAuth start we redirect via top-level navigation.
    // For simplicity, browsers can pass token in querystring after we add support; for now we open it.
    window.location.href = url + `?token=${token}`;
  };

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-semibold">Accounts</h2>

      <div className="rounded border bg-white p-4">
        <h3 className="mb-2 font-medium">Connect with credentials</h3>
        <div className="grid gap-2 md:grid-cols-3">
          <select
            value={platform}
            onChange={(e) => setPlatform(e.target.value)}
            className="rounded border p-2"
          >
            {(platforms || []).map((p: any) => (
              <option key={p.key} value={p.key}>
                {p.name} {p.needs_app_review ? "(app review)" : ""}
              </option>
            ))}
          </select>
          <input
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            placeholder="handle / display name"
            className="rounded border p-2"
          />
          <button
            onClick={connect}
            className="rounded bg-slate-900 px-3 py-2 text-white"
          >
            Connect
          </button>
        </div>
        <textarea
          value={credsJson}
          onChange={(e) => setCredsJson(e.target.value)}
          rows={3}
          className="mt-2 w-full rounded border p-2 font-mono text-xs"
          placeholder='{"access_token": "..."}'
        />
        {err && <p className="mt-2 text-sm text-red-600">{err}</p>}
        <p className="mt-2 text-xs text-slate-500">
          Or use{" "}
          <button onClick={() => startOAuth(platform)} className="underline">
            OAuth flow
          </button>{" "}
          (Twitter, LinkedIn supported).
        </p>
      </div>

      <ul className="space-y-1">
        {(accounts || []).map((a: any) => (
          <li
            key={a.id}
            className="flex items-center justify-between rounded border bg-white p-2 text-sm"
          >
            <span>
              <span className="rounded bg-slate-100 px-2 py-0.5 text-xs">{a.platform}</span>{" "}
              @{a.handle}
            </span>
            <div className="flex items-center gap-3">
              <span className="text-xs text-slate-500">{a.status}</span>
              <button
                onClick={() => disconnect(a.id)}
                className="text-xs text-red-600 hover:underline"
              >
                Disconnect
              </button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
