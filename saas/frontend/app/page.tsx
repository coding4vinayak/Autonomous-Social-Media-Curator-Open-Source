"use client";
import useSWR from "swr";
import { api } from "../lib/api";

export default function Dashboard() {
  const { data: summary } = useSWR("/analytics/summary?days=30", api);
  const { data: posts } = useSWR("/posts/?status=scheduled", api);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Dashboard</h2>

      <section>
        <h3 className="mb-2 font-medium">Last 30 days by platform</h3>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          {(summary || []).map((row: any) => (
            <div key={row.platform} className="rounded border bg-white p-3">
              <div className="text-xs uppercase text-slate-500">{row.platform}</div>
              <div className="text-xl font-semibold">{row.impressions} views</div>
              <div className="text-xs text-slate-500">
                {row.likes} likes · {row.comments} comments · {row.shares} shares
              </div>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h3 className="mb-2 font-medium">Up next</h3>
        <ul className="space-y-1">
          {(posts || []).slice(0, 10).map((p: any) => (
            <li key={p.id} className="rounded border bg-white p-2 text-sm">
              #{p.id} — {p.body.slice(0, 120)}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
