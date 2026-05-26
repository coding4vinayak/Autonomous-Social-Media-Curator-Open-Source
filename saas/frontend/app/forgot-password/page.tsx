"use client";
import { useState } from "react";
import Link from "next/link";

import { api } from "../../lib/api";

export default function Forgot() {
  const [email, setEmail] = useState("");
  const [done, setDone] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    await api("/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
    });
    setDone(true);
  };

  return (
    <div className="mx-auto mt-24 max-w-sm">
      <h1 className="mb-6 text-2xl font-bold">Forgot password</h1>
      {done ? (
        <p className="text-sm text-slate-600">
          If an account exists, a reset link has been sent. Check your inbox.
        </p>
      ) : (
        <form onSubmit={submit} className="space-y-3">
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Email"
            autoComplete="email"
            className="w-full rounded border p-2"
            required
          />
          <button type="submit" className="w-full rounded bg-slate-900 py-2 text-white">
            Send reset link
          </button>
        </form>
      )}
      <p className="mt-4 text-sm text-slate-500">
        <Link href="/login" className="underline">
          Back to sign in
        </Link>
      </p>
    </div>
  );
}
