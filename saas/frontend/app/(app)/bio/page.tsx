"use client";
import { useState } from "react";
import useSWR from "swr";

import { api, APIError } from "../../../lib/api";

export default function Bio() {
  const { data, mutate } = useSWR("/bio/", api);
  const [slug, setSlug] = useState("");
  const [title, setTitle] = useState("");
  const [bio, setBio] = useState("");
  const [err, setErr] = useState("");

  const create = async () => {
    setErr("");
    try {
      await api("/bio/", {
        method: "POST",
        body: JSON.stringify({ slug, title, bio }),
      });
      setSlug("");
      setTitle("");
      setBio("");
      mutate();
    } catch (e: any) {
      setErr(e instanceof APIError ? e.detail : String(e));
    }
  };

  // Public page is served by the API at <api>/p/<slug>
  const apiHost =
    (process.env.NEXT_PUBLIC_API_URL as string) || "http://localhost:8000";

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Link in bio</h2>

      <section className="rounded border bg-white p-4 space-y-2">
        <h3 className="font-medium">New page</h3>
        <input
          value={slug}
          onChange={(e) => setSlug(e.target.value.toLowerCase())}
          placeholder="your-handle"
          pattern="[a-z0-9-]{3,64}"
          className="w-full rounded border p-2"
        />
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Page title"
          className="w-full rounded border p-2"
        />
        <textarea
          value={bio}
          onChange={(e) => setBio(e.target.value)}
          placeholder="Short bio"
          rows={3}
          className="w-full rounded border p-2"
        />
        <button onClick={create} className="rounded bg-slate-900 px-3 py-2 text-white">
          Create
        </button>
        {err && <p className="text-sm text-red-600">{err}</p>}
      </section>

      <section>
        <ul className="space-y-2">
          {(data || []).map((p: any) => (
            <li key={p.id} className="rounded border bg-white p-3 text-sm">
              <div className="font-medium">{p.title}</div>
              <a
                href={`${apiHost}/p/${p.slug}`}
                target="_blank"
                rel="noreferrer"
                className="text-xs text-blue-600 underline"
              >
                {`${apiHost}/p/${p.slug}`}
              </a>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
