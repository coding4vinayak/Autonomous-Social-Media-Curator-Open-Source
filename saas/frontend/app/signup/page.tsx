"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";

import { api, apiTyped, setToken, APIError } from "../../lib/api";

export default function Signup() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [orgName, setOrgName] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setBusy(true);
    try {
      const r = await apiTyped<{ access_token: string }>("/auth/signup", {
        method: "POST",
        body: JSON.stringify({ email, password, org_name: orgName }),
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
      <h1 className="mb-6 text-2xl font-bold">Create your workspace</h1>
      <form onSubmit={submit} className="space-y-3">
        <input
          value={orgName}
          onChange={(e) => setOrgName(e.target.value)}
          placeholder="Workspace / company name"
          minLength={2}
          className="w-full rounded border p-2"
          required
        />
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Work email"
          autoComplete="email"
          className="w-full rounded border p-2"
          required
        />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password (min 8 chars)"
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
          {busy ? "..." : "Sign up"}
        </button>
        {err && <p className="text-sm text-red-600">{err}</p>}
      </form>
      <p className="mt-4 text-sm text-slate-500">
        Already have an account?{" "}
        <Link href="/login" className="underline">
          Sign in
        </Link>
      </p>
    </div>
  );
}
