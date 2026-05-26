"use client";
import useSWR from "swr";
import { api } from "../../lib/api";

export default function Calendar() {
  const start = new Date();
  start.setDate(start.getDate() - 7);
  const end = new Date();
  end.setDate(end.getDate() + 30);

  const { data } = useSWR(
    `/calendar/?start=${start.toISOString()}&end=${end.toISOString()}`,
    api
  );

  // Group by day. Real impl would use react-big-calendar / fullcalendar.
  const byDay: Record<string, any[]> = {};
  for (const t of data || []) {
    const day = (t.scheduled_at || "").slice(0, 10);
    (byDay[day] ||= []).push(t);
  }

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-semibold">Calendar</h2>
      {Object.entries(byDay).map(([day, items]) => (
        <div key={day}>
          <h3 className="font-medium">{day}</h3>
          <ul className="space-y-1">
            {items.map((it) => (
              <li key={it.id} className="rounded border bg-white p-2 text-sm">
                <span className="text-slate-500">
                  {new Date(it.scheduled_at).toLocaleTimeString()}
                </span>{" "}
                — {it.body}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
