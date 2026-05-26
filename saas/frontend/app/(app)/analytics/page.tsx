"use client";
import { useState } from "react";
import useSWR from "swr";
import {
  Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis, CartesianGrid, Legend,
} from "recharts";

import { api } from "../../../lib/api";

export default function Analytics() {
  const [days, setDays] = useState(30);
  const { data } = useSWR(`/analytics/summary?days=${days}`, api);

  const chartData = (data || []).map((row: any) => ({
    name: row.platform,
    impressions: Number(row.impressions || 0),
    likes: Number(row.likes || 0),
    comments: Number(row.comments || 0),
    shares: Number(row.shares || 0),
    clicks: Number(row.clicks || 0),
  }));

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-semibold">Analytics</h2>
        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="rounded border p-2 text-sm"
        >
          {[7, 14, 30, 90].map((d) => (
            <option key={d} value={d}>
              Last {d} days
            </option>
          ))}
        </select>
      </div>

      <div className="rounded border bg-white p-4">
        {chartData.length ? (
          <div style={{ height: 320 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="impressions" stroke="#0f172a" />
                <Line type="monotone" dataKey="likes" stroke="#10b981" />
                <Line type="monotone" dataKey="comments" stroke="#3b82f6" />
                <Line type="monotone" dataKey="shares" stroke="#f59e0b" />
                <Line type="monotone" dataKey="clicks" stroke="#ef4444" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-sm text-slate-500">No data yet.</p>
        )}
      </div>

      <table className="w-full overflow-hidden rounded border bg-white text-sm">
        <thead className="bg-slate-50">
          <tr>
            <th className="p-2 text-left">Platform</th>
            <th className="p-2 text-right">Impressions</th>
            <th className="p-2 text-right">Likes</th>
            <th className="p-2 text-right">Comments</th>
            <th className="p-2 text-right">Shares</th>
            <th className="p-2 text-right">Clicks</th>
          </tr>
        </thead>
        <tbody>
          {chartData.map((r: any) => (
            <tr key={r.name} className="border-t">
              <td className="p-2">{r.name}</td>
              <td className="p-2 text-right">{r.impressions}</td>
              <td className="p-2 text-right">{r.likes}</td>
              <td className="p-2 text-right">{r.comments}</td>
              <td className="p-2 text-right">{r.shares}</td>
              <td className="p-2 text-right">{r.clicks}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
