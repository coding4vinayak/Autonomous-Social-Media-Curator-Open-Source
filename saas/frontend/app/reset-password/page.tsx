"use client";
import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";

import { api, APIError } from "../../lib/api";

function ResetInner() {
  const router = useRouter();
  const params = useSearchParams();
  const token = params.get("token") || "";
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr("");
    try {
      await api("/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token, password }),
      });
      router.push("/login");
    } catch (e: any) {
      setErr(e instanceof APIError ? e.detail : String(e));
    } finally {
      setBusy(false);
    }
  };

  if (!token) {
    return (
      <div className="mx-auto mt-24 max-w-sm">
        <p className="text-sm text-red-600">Missing token.</p>
      </div>
    );
  }

  return (
    <div className="mx-auto mt-24 max-w-sm">
      <h1 className="mb-6 text-2xl font-bold">Choose a new password</h1>
      <form onSubmit={submit} className="space-y-3">
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="New password (min 8)"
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
          Set password
        </button>
        {err && <p className="text-sm text-red-600">{err}</p>}
      </form>
    </div>
  );
}

export default function Reset() {
  return (
    <Suspense fallback={null}>
      <ResetInner />
    </Suspense>
  );
}
