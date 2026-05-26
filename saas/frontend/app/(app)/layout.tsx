"use client";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { ReactNode } from "react";

import AuthGuard from "../../components/AuthGuard";
import { setToken } from "../../lib/api";

const NAV: [string, string][] = [
  ["/", "Dashboard"],
  ["/calendar", "Calendar"],
  ["/compose", "Compose"],
  ["/queues", "Queues"],
  ["/inbox", "Inbox"],
  ["/approvals", "Approvals"],
  ["/analytics", "Analytics"],
  ["/reports", "Reports"],
  ["/accounts", "Accounts"],
  ["/rss", "RSS"],
  ["/bio", "Link in bio"],
  ["/team", "Team"],
  ["/webhooks", "Webhooks"],
  ["/settings", "Settings"],
  ["/billing", "Billing"],
];

export default function AppLayout({ children }: { children: ReactNode }) {
  const path = usePathname();
  const router = useRouter();

  const logout = () => {
    setToken(null);
    router.push("/login");
  };

  return (
    <AuthGuard>
      <div className="flex min-h-screen">
        <aside className="w-56 border-r bg-white p-4">
          <h1 className="mb-6 text-lg font-bold">Scheduler</h1>
          <nav className="flex flex-col gap-1">
            {NAV.map(([href, label]) => {
              const active = href === "/" ? path === "/" : path.startsWith(href);
              return (
                <Link
                  key={href}
                  href={href}
                  className={`rounded px-3 py-2 text-sm hover:bg-slate-100 ${
                    active ? "bg-slate-100 font-medium" : ""
                  }`}
                >
                  {label}
                </Link>
              );
            })}
          </nav>
          <button
            onClick={logout}
            className="mt-8 w-full rounded border px-3 py-2 text-left text-sm hover:bg-slate-50"
          >
            Sign out
          </button>
        </aside>
        <main className="flex-1 p-6">{children}</main>
      </div>
    </AuthGuard>
  );
}
