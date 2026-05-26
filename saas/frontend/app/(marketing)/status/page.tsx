"use client";
import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Component {
  status: "operational" | "degraded" | "down" | "unknown";
}

interface StatusData {
  status: string;
  components: Record<string, Component>;
}

const STATUS_COLORS: Record<string, string> = {
  operational: "bg-emerald-400",
  degraded: "bg-amber-400",
  down: "bg-red-500",
  unknown: "bg-slate-300",
};

const STATUS_LABELS: Record<string, string> = {
  operational: "All systems operational",
  degraded: "Partial degradation",
  major_outage: "Major outage",
};

export default function Status() {
  const [data, setData] = useState<StatusData | null>(null);
  const [error, setError] = useState("");
  const [lastCheck, setLastCheck] = useState<Date | null>(null);

  const refresh = async () => {
    try {
      const r = await fetch(`${API}/status`);
      if (!r.ok) throw new Error(`${r.status}`);
      setData(await r.json());
      setLastCheck(new Date());
      setError("");
    } catch (e: any) {
      setError(`Unable to reach API: ${e.message}`);
    }
  };

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 30000); // every 30s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="mx-auto max-w-2xl py-12">
      <h1 className="text-3xl font-bold">System Status</h1>

      {error && (
        <div className="mt-4 rounded border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          {error}
        </div>
      )}

      {data && (
        <>
          <div className="mt-6 rounded border bg-white p-6 text-center">
            <div
              className={`mx-auto mb-3 h-4 w-4 rounded-full ${
                STATUS_COLORS[data.status] || STATUS_COLORS.unknown
              }`}
            />
            <p className="text-lg font-semibold">
              {STATUS_LABELS[data.status] || data.status}
            </p>
          </div>

          <div className="mt-6 space-y-2">
            {Object.entries(data.components).map(([name, comp]) => (
              <div
                key={name}
                className="flex items-center justify-between rounded border bg-white p-3"
              >
                <span className="font-medium capitalize">{name}</span>
                <span className="flex items-center gap-2 text-sm">
                  <span
                    className={`inline-block h-2.5 w-2.5 rounded-full ${
                      STATUS_COLORS[comp.status] || STATUS_COLORS.unknown
                    }`}
                  />
                  {comp.status}
                </span>
              </div>
            ))}
          </div>

          {lastCheck && (
            <p className="mt-6 text-center text-xs text-slate-400">
              Last checked: {lastCheck.toLocaleTimeString()} (auto-refreshes every 30s)
            </p>
          )}
        </>
      )}
    </div>
  );
}
