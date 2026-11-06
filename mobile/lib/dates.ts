/** Local calendar-day and time helpers for the admin and activity screens. */

const pad = (n: number) => String(n).padStart(2, '0');

/** The phone's IANA time zone ("Asia/Karachi"), or null if the runtime cannot tell. */
export function deviceTimeZone(): string | null {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || null;
  } catch {
    return null;
  }
}

/** A Date's local calendar day as YYYY-MM-DD. */
export function localDay(date: Date = new Date()): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

/** A Date's local time as HH:MM (24-hour). */
export function localTime(date: Date): string {
  return `${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

/** Local midnight at the start of a YYYY-MM-DD day, or null if it is not a real date. */
export function dayStart(day: string): Date | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(day);
  if (!m) return null;
  const d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  return localDay(d) === day ? d : null;
}

/** The YYYY-MM-DD day ``delta`` days from ``day``. */
export function shiftDay(day: string, delta: number): string {
  const d = dayStart(day) ?? new Date();
  return localDay(new Date(d.getFullYear(), d.getMonth(), d.getDate() + delta));
}

/** A local date and HH:MM time as a Date, or null if either is not valid. */
export function combineDayTime(day: string, time: string): Date | null {
  const start = dayStart(day);
  const m = /^(\d{1,2}):(\d{2})$/.exec(time.trim());
  if (!start || !m) return null;
  const hours = Number(m[1]);
  const minutes = Number(m[2]);
  if (hours > 23 || minutes > 59) return null;
  return new Date(start.getFullYear(), start.getMonth(), start.getDate(), hours, minutes);
}

/** "Today", "Yesterday", "Tomorrow", else "Mon 9 Nov". */
export function dayLabel(day: string, today: string = localDay()): string {
  if (day === today) return 'Today';
  if (day === shiftDay(today, -1)) return 'Yesterday';
  if (day === shiftDay(today, 1)) return 'Tomorrow';
  const d = dayStart(day);
  if (!d) return day;
  return d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' });
}

/** "2 h 05 min", "45 min", "0 min"; null for a missing figure. */
export function formatMinutes(minutes: number | null | undefined): string | null {
  if (minutes == null || Number.isNaN(minutes)) return null;
  const total = Math.round(minutes);
  if (total < 60) return `${total} min`;
  return `${Math.floor(total / 60)} h ${pad(total % 60)} min`;
}

/** Clock time of an ISO timestamp in the phone's zone, or "—". */
export function clock(iso: string | null | undefined): string {
  if (!iso) return '—';
  return new Date(iso).toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' });
}
