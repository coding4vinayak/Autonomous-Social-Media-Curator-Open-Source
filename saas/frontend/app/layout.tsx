import "./globals.css";
import Link from "next/link";
import type { ReactNode } from "react";

export const metadata = { title: "Social Scheduler" };

const NAV = [
  ["/", "Dashboard"],
  ["/calendar", "Calendar"],
  ["/compose", "Compose"],
  ["/queues", "Queues"],
  ["/inbox", "Inbox"],
  ["/analytics", "Analytics"],
  ["/accounts", "Accounts"],
  ["/billing", "Billing"],
];

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900">
        <div className="flex min-h-screen">
          <aside className="w-56 border-r bg-white p-4">
            <h1 className="mb-6 text-lg font-bold">Scheduler</h1>
            <nav className="flex flex-col gap-1">
              {NAV.map(([href, label]) => (
                <Link
                  key={href}
                  href={href}
                  className="rounded px-3 py-2 text-sm hover:bg-slate-100"
                >
                  {label}
                </Link>
              ))}
            </nav>
          </aside>
          <main className="flex-1 p-6">{children}</main>
        </div>
      </body>
    </html>
  );
}
