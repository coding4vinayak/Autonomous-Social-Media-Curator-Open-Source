"use client";
import { useState } from "react";

import { getToken } from "../../../lib/api";

export default function Reports() {
  const [days, setDays] = useState(30);
  const [busy, setBusy] = useState(false);

  const download = async () => {
    setBusy(true);
    try {
      const token = getToken();
      const apiHost = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const r = await fetch(`${apiHost}/v1/reports/analytics.pdf?days=${days}`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!r.ok) {
        alert(`Download failed: ${r.status}`);
        return;
      }
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `report-${days}d.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-semibold">Reports</h2>
      <p className="text-sm text-slate-600">
        Branded PDF analytics summaries for client reporting.
      </p>

      <div className="rounded border bg-white p-4 flex items-end gap-3">
        <label className="block text-sm">
          <span className="block text-slate-600">Range</span>
          <select
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            className="mt-1 rounded border p-2"
          >
            {[7, 14, 30, 60, 90].map((d) => (
              <option key={d} value={d}>
                Last {d} days
              </option>
            ))}
          </select>
        </label>
        <button
          onClick={download}
          disabled={busy}
          className="rounded bg-slate-900 px-4 py-2 text-white disabled:opacity-50"
        >
          {busy ? "Preparing…" : "Download PDF"}
        </button>
      </div>
    </div>
  );
}
