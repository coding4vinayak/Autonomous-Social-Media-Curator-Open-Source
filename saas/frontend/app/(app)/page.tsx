"use client";
import useSWR from "swr";
import {
  Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

import { api } from "../../lib/api";

export default function Dashboard() {
  const { data: summary } = useSWR("/analytics/summary?days=30", api);
  const { data: posts } = useSWR("/posts/?status=scheduled", api);

  const chartData = (summary || []).map((row: any) => ({
    name: row.platform,
    impressions: row.impressions || 0,
    likes: row.likes || 0,
    shares: row.shares || 0,
  }));

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Dashboard</h2>

      <section className="rounded border bg-white p-4">
        <h3 className="mb-3 font-medium">Last 30 days by platform</h3>
        {chartData.length ? (
          <div style={{ height: 280 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="impressions" fill="#0f172a" />
                <Bar dataKey="likes" fill="#64748b" />
                <Bar dataKey="shares" fill="#94a3b8" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-sm text-slate-500">No data yet — connect an account and post.</p>
        )}
      </section>

      <section>
        <h3 className="mb-2 font-medium">Up next</h3>
        {(posts || []).length === 0 && (
          <p className="text-sm text-slate-500">Nothing scheduled.</p>
        )}
        <ul className="space-y-1">
          {(posts || []).slice(0, 10).map((p: any) => (
            <li key={p.id} className="rounded border bg-white p-2 text-sm">
              #{p.id} · {p.body.slice(0, 140)}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
