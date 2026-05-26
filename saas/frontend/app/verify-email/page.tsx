"use client";
import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";

import { api } from "../../lib/api";

function VerifyInner() {
  const params = useSearchParams();
  const token = params.get("token") || "";
  const [msg, setMsg] = useState("Verifying…");

  useEffect(() => {
    if (!token) {
      setMsg("Missing token.");
      return;
    }
    api("/auth/verify-email", {
      method: "POST",
      body: JSON.stringify({ token }),
    })
      .then(() => setMsg("Email verified. You can close this tab."))
      .catch((e) => setMsg(`Failed: ${e.detail || e.message || e}`));
  }, [token]);

  return (
    <div className="mx-auto mt-24 max-w-sm text-center">
      <h1 className="text-2xl font-bold">Email verification</h1>
      <p className="mt-4 text-sm text-slate-700">{msg}</p>
      <p className="mt-6 text-sm">
        <Link href="/" className="underline">
          Go to dashboard
        </Link>
      </p>
    </div>
  );
}

export default function Verify() {
  return (
    <Suspense fallback={null}>
      <VerifyInner />
    </Suspense>
  );
}
