"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";

import { api, apiTyped, APIError, setToken } from "../../../lib/api";

export default function AcceptInvite() {
  const router = useRouter();
  const params = useParams<{ token: string }>();
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr("");
    try {
      const r = await apiTyped<{ access_token: string }>("/team/accept", {
        method: "POST",
        body: JSON.stringify({ token: params.token, name, password }),
      });
      setToken(r.access_token);
      router.push("/");
    } catch (e: any) {
      setErr(e instanceof APIError ? e.detail : String(e));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto mt-24 max-w-sm">
      <h1 className="mb-6 text-2xl font-bold">Accept invitation</h1>
      <form onSubmit={submit} className="space-y-3">
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Your name"
          className="w-full rounded border p-2"
          required
        />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Choose a password (min 8)"
          minLength={8}
          autoComplete="new-password"
          className="w-full rounded border p-2"
          required
        />
        <button
          type="submit"
          disabled={busy}
          className="w-full rounded bg-slate-900 py-2 text-white disabled:opacity-50"
        >
          Accept
        </button>
        {err && <p className="text-sm text-red-600">{err}</p>}
      </form>
    </div>
  );
}
