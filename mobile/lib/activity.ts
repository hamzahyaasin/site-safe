import { api, asList } from './api';
import { dayStart, deviceTimeZone, shiftDay } from './dates';
import type { Alert } from './types';

/** A clipped interval within the day; ``open`` when it had not ended (it runs to now or midnight). */
export interface Interval {
  start: string;
  end: string;
  open: boolean;
}

export interface ZoneVisit extends Interval {
  zone: number | null;
  zone_name: string | null;
  /** Placed by a simulated vest; left out of zone minutes. */
  simulated?: boolean;
}

/**
 * A break: an idle period at least the shift's break threshold long
 * ("idle"), or a gap between two sessions within one shift run ("away").
 */
export interface BreakInterval extends Interval {
  kind?: 'idle' | 'away';
  shift?: number | null;
  shift_name?: string | null;
  threshold_minutes?: number;
}

/** A run of a shift that applies to the worker, clipped to the day. */
export interface ShiftRun {
  shift: number;
  shift_name: string;
  zone: number | null;
  start: string;
  end: string;
}

/** One worker's day from /api/v1/activity/timeline/ (workers/timeline.py). */
export interface Timeline {
  worker: number;
  worker_name: string;
  date: string;
  timezone: string;
  sessions: Interval[];
  idle: Interval[];
  /** Break periods; present on servers that derive breaks from shifts. */
  breaks?: BreakInterval[];
  /** Shift runs that applied to the worker; present on servers with shift schedules. */
  shifts?: ShiftRun[];
  zones: ZoneVisit[];
  first_check_in: string | null;
  last_check_out: string | null;
  on_site_minutes: number;
  idle_minutes: number;
  /** Total break time; present on servers that derive breaks. */
  break_minutes?: number;
  zone_minutes: Record<string, number>;
  evidence_sources: string[];
  has_activity: boolean;
}

function query(params: Record<string, string | number | null | undefined>): string {
  return Object.entries(params)
    .filter(([, v]) => v !== null && v !== undefined && v !== '')
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`)
    .join('&');
}

/** A worker's timeline for a YYYY-MM-DD day in the phone's time zone. */
export function fetchTimeline(workerId: number, day: string, tz = deviceTimeZone()): Promise<Timeline> {
  return api.get<Timeline>(`v1/activity/timeline/?${query({ worker_id: workerId, date: day, tz })}`);
}

/**
 * The worker's alerts (violations, SOS, falls…) on a day, newest first. The
 * alerts API filters by day but not by worker, so the day's alerts are
 * fetched and narrowed here.
 */
export async function fetchWorkerAlerts(workerId: number, day: string, tz = deviceTimeZone()): Promise<Alert[]> {
  const list = asList(await api.get<Alert[]>(`alerts/?${query({ start_date: day, end_date: day, tz })}`));
  return list
    .filter((a) => a.worker === workerId)
    .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
}

/** "Break (idle)", "Break (away) · Day shift". */
export function describeBreak(b: BreakInterval): string {
  const kind = b.kind === 'away' ? 'away' : b.kind === 'idle' ? 'idle' : null;
  return [kind ? `Break (${kind})` : 'Break', b.shift_name].filter(Boolean).join(' · ');
}

/** Whether a live alert belongs on this worker's day view. */
export function alertOnDay(alert: Alert, workerId: number, day: string): boolean {
  const start = dayStart(day);
  const end = dayStart(shiftDay(day, 1));
  if (alert?.worker !== workerId || !start || !end) return false;
  const at = new Date(alert.timestamp).getTime();
  return at >= start.getTime() && at < end.getTime();
}

/** Where an interval sits on the day's bar, as fractions (0–1) of the day. */
export function intervalSpan(day: string, interval: Pick<Interval, 'start' | 'end'>): { left: number; width: number } | null {
  const start = dayStart(day);
  const end = dayStart(shiftDay(day, 1));
  if (!start || !end) return null;
  const length = end.getTime() - start.getTime();
  const a = Math.max(0, new Date(interval.start).getTime() - start.getTime());
  const b = Math.min(length, new Date(interval.end).getTime() - start.getTime());
  if (b <= a) return null;
  return { left: a / length, width: (b - a) / length };
}

/** Length of an interval in minutes. */
export function intervalMinutes(interval: Pick<Interval, 'start' | 'end'>): number {
  return (new Date(interval.end).getTime() - new Date(interval.start).getTime()) / 60000;
}
