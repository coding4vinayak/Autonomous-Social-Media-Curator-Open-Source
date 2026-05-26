import Link from "next/link";
import { ReactNode } from "react";

export default function MarketingLayout({ children }: { children: ReactNode }) {
  return (
    <div>
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between p-4">
          <Link href="/home" className="font-bold">
            Social Scheduler
          </Link>
          <nav className="flex items-center gap-4 text-sm">
            <Link href="/pricing">Pricing</Link>
            <Link href="/status">Status</Link>
            <Link href="/privacy">Privacy</Link>
            <Link href="/terms">Terms</Link>
            <Link href="/login" className="rounded border px-3 py-1.5">
              Sign in
            </Link>
            <Link href="/signup" className="rounded bg-slate-900 px-3 py-1.5 text-white">
              Start free
            </Link>
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl p-6">{children}</main>
      <footer className="mt-16 border-t bg-white">
        <div className="mx-auto max-w-6xl p-6 text-xs text-slate-500">
          © {new Date().getFullYear()} Social Scheduler. Open source.
        </div>
      </footer>
    </div>
  );
}
