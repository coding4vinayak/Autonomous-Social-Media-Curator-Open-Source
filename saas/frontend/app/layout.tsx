import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "Social Scheduler",
  description: "Multi-platform social media engagement scheduler",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 text-slate-900 antialiased">
        {children}
      </body>
    </html>
  );
}
