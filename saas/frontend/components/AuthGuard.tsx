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
      router.replace(`/login?next=${encodeURIComponent(path)}`);
      return;
    }
    setOk(true);
  }, [router, path]);

  if (!ok) return null;
  return <>{children}</>;
}
