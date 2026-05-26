"use client";
import { useMemo } from "react";
import useSWR from "swr";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/daygrid";
import timeGridPlugin from "@fullcalendar/timegrid";
import interactionPlugin from "@fullcalendar/interaction";

import { api } from "../../../lib/api";

export default function Calendar() {
  const start = useMemo(() => {
    const d = new Date();
    d.setDate(d.getDate() - 14);
    return d;
  }, []);
  const end = useMemo(() => {
    const d = new Date();
    d.setDate(d.getDate() + 60);
    return d;
  }, []);

  const { data } = useSWR(
    `/calendar/?start=${start.toISOString()}&end=${end.toISOString()}`,
    api,
  );

  const events = (data || []).map((t: any) => ({
    id: String(t.id),
    title: t.body,
    start: t.scheduled_at,
    classNames:
      t.status === "published"
        ? ["bg-emerald-100", "text-emerald-900"]
        : t.status === "failed"
        ? ["bg-red-100", "text-red-900"]
        : ["bg-slate-100", "text-slate-900"],
  }));

  return (
    <div>
      <h2 className="mb-4 text-2xl font-semibold">Calendar</h2>
      <div className="rounded border bg-white p-3">
        <FullCalendar
          plugins={[dayGridPlugin, timeGridPlugin, interactionPlugin]}
          initialView="dayGridMonth"
          headerToolbar={{
            left: "prev,next today",
            center: "title",
            right: "dayGridMonth,timeGridWeek,timeGridDay",
          }}
          height="auto"
          events={events}
          editable={false}
          dayMaxEvents={3}
        />
      </div>
    </div>
  );
}
