"use client";
import { useState } from "react";
import useSWR from "swr";

import { api, APIError } from "../../../lib/api";

export default function Team() {
  const { data: members, mutate } = useSWR("/team/", api);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("editor");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  const invite = async () => {
    setBusy(true);
    setMsg("");
    try {
      await api("/team/invite", {
        method: "POST",
        body: JSON.stringify({ email, role }),
      });
      setMsg("Invite sent.");
      setEmail("");
      mutate();
    } catch (e: any) {
      setMsg(e instanceof APIError ? e.detail : String(e));
    } finally {
      setBusy(false);
    }
  };

  const remove = async (id: number) => {
    if (!confirm("Remove member?")) return;
    await api(`/team/members/${id}`, { method: "DELETE" });
    mutate();
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Team</h2>

      <section className="rounded border bg-white p-4">
        <h3 className="mb-2 font-medium">Invite by email</h3>
        <div className="flex flex-wrap gap-2">
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="teammate@company.com"
            className="flex-1 rounded border p-2"
            required
          />
          <select
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="rounded border p-2"
          >
            {["viewer", "approver", "editor", "admin"].map((r) => (
              <option key={r}>{r}</option>
            ))}
          </select>
          <button
            onClick={invite}
            disabled={busy || !email}
            className="rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
          >
            Send invite
          </button>
        </div>
        {msg && <p className="mt-2 text-sm text-slate-600">{msg}</p>}
      </section>

      <section>
        <h3 className="mb-2 font-medium">Members</h3>
        <ul className="space-y-1">
          {(members || []).map((m: any) => (
            <li
              key={m.id}
              className="flex items-center justify-between rounded border bg-white p-2 text-sm"
            >
              <span>
                {m.name || m.email} <span className="text-xs text-slate-500">· {m.role}</span>
                {!m.email_verified && (
                  <span className="ml-2 rounded bg-amber-100 px-1.5 text-xs text-amber-800">
                    unverified
                  </span>
                )}
              </span>
              {m.role !== "owner" && (
                <button onClick={() => remove(m.id)} className="text-xs text-red-600">
                  Remove
                </button>
              )}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
