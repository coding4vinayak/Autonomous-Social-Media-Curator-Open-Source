"use client";
import { ReactNode, useEffect, useState } from "react";
import { useRouter, usePathname } from "next/navigation";

import { getToken } from "../lib/api";

export default function AuthGuard({ children }: { children: ReactNode }) {
  const router = useRouter();
  const path = usePathname();
  const [ok, setOk] = useState(false);

  useEffect(() => {
    if (!getToken()) {
      // First-time visitors land on the marketing page; existing users on /login.
      router.replace(path === "/" ? "/home" : `/login?next=${encodeURIComponent(path)}`);
      return;
    }
    setOk(true);
  }, [router, path]);

  if (!ok) return null;
  return <>{children}</>;
}
