import { api, asList } from './api';
import type { Zone } from './types';

/**
 * A shift from /api/v1/shifts/: the hours a zone (or, with no zone, the
 * whole site) is staffed. Times are wall-clock times in the site's time
 * zone (``timezone``). An ``end_time`` not after ``start_time`` ends the
 * next day; equal times are a 24-hour shift. ``days_of_week`` are the days
 * the shift starts on, 0 = Monday.
 *
 * While any active shift exists, routine camera alerts (PPE, vehicle
 * proximity, inactivity) are only recorded inside a shift; safety-critical
 * alerts always are. Shifts also set the break threshold.
 */
export interface Shift {
  id: number;
  name: string;
  days_of_week: number[];
  /** "HH:MM:SS" */
  start_time: string;
  end_time: string;
  zone: number | null;
  zone_name: string | null;
  break_threshold_minutes: number;
  is_active: boolean;
  crosses_midnight: boolean;
  duration_minutes: number;
  /** Active and under way now. */
  is_running: boolean;
  /** IANA time zone the times are in (the site's). */
  timezone: string;
  created_at: string;
  updated_at: string;
}

export interface ShiftBody {
  name: string;
  days_of_week: number[];
  start_time: string;
  end_time: string;
  zone: number | null;
  break_threshold_minutes: number;
}

/** The server's limits (ShiftSerializer). */
export const DEFAULT_BREAK_MINUTES = 15;
export const MAX_BREAK_MINUTES = 240;

export const DAY_NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

/**
 * "Every day", "Mon–Fri", "Sat, Sun", "Mon–Wed, Fri": consecutive days
 * (three or more) collapse into a range. Days are 0 = Monday.
 */
export function daysLabel(days: number[]): string {
  const sorted = [...new Set(days)].filter((d) => d >= 0 && d <= 6).sort((a, b) => a - b);
  if (sorted.length === 7) return 'Every day';
  if (!sorted.length) return 'No days';
  const parts: string[] = [];
  let i = 0;
  while (i < sorted.length) {
    let j = i;
    while (j + 1 < sorted.length && sorted[j + 1] === sorted[j] + 1) j += 1;
    if (j - i >= 2) parts.push(`${DAY_NAMES[sorted[i]]}–${DAY_NAMES[sorted[j]]}`);
    else for (let k = i; k <= j; k += 1) parts.push(DAY_NAMES[sorted[k]]);
    i = j + 1;
  }
  return parts.join(', ');
}

/** "7:05", "07:05" or "07:05:00" as "07:05"; null if it is not a 24-hour time. */
export function parseTime(input: string): string | null {
  const m = /^(\d{1,2}):(\d{2})(?::\d{2})?$/.exec(input.trim());
  if (!m) return null;
  const hours = Number(m[1]);
  const minutes = Number(m[2]);
  if (hours > 23 || minutes > 59) return null;
  return `${String(hours).padStart(2, '0')}:${m[2]}`;
}

/** The "HH:MM" of an API time ("HH:MM:SS"). */
export function shortTime(apiTime: string): string {
  return parseTime(apiTime) ?? apiTime;
}

/** Whether a shift from ``start`` to ``end`` ("HH:MM") ends the next day, as the server decides it. */
export function endsNextDay(start: string, end: string): boolean {
  return end <= start;
}

/** "07:00–15:00", "22:00–06:00 (ends next day)", "06:00–06:00 (24 hours)". */
export function timesLabel(shift: Pick<Shift, 'start_time' | 'end_time'>): string {
  const start = shortTime(shift.start_time);
  const end = shortTime(shift.end_time);
  if (start === end) return `${start}–${end} (24 hours)`;
  return endsNextDay(start, end) ? `${start}–${end} (ends next day)` : `${start}–${end}`;
}

/** What the form holds; times are "HH:MM" text, the threshold is text until checked. */
export interface ShiftDraft {
  name: string;
  days: number[];
  startTime: string;
  endTime: string;
  zone: number | null;
  breakMinutes: string;
}

export type ShiftErrors = Partial<
  Record<'name' | 'days_of_week' | 'start_time' | 'end_time' | 'break_threshold_minutes', string>
>;

/** A blank draft: a weekday day shift for the whole site. */
export function newDraft(): ShiftDraft {
  return { name: '', days: [0, 1, 2, 3, 4], startTime: '08:00', endTime: '17:00', zone: null, breakMinutes: String(DEFAULT_BREAK_MINUTES) };
}

export function draftFrom(shift: Shift): ShiftDraft {
  return {
    name: shift.name,
    days: [...shift.days_of_week],
    startTime: shortTime(shift.start_time),
    endTime: shortTime(shift.end_time),
    zone: shift.zone,
    breakMinutes: String(shift.break_threshold_minutes),
  };
}

/**
 * Check a draft the way the server will (ShiftSerializer) so most mistakes
 * are caught before sending; the server's own errors are still shown if it
 * disagrees. Returns the request body when the draft is valid.
 */
export function validateShift(draft: ShiftDraft): { errors: ShiftErrors; body?: ShiftBody } {
  const errors: ShiftErrors = {};
  const name = draft.name.trim();
  if (!name) errors.name = 'Name is required.';
  else if (name.length > 60) errors.name = 'Keep the name to 60 characters.';
  const days = [...new Set(draft.days)].sort((a, b) => a - b);
  if (!days.length) errors.days_of_week = 'Choose at least one day.';
  const start = parseTime(draft.startTime);
  const end = parseTime(draft.endTime);
  if (!start) errors.start_time = 'Enter the start as HH:MM (24-hour).';
  if (!end) errors.end_time = 'Enter the end as HH:MM (24-hour).';
  const minutes = /^\d+$/.test(draft.breakMinutes.trim()) ? Number(draft.breakMinutes.trim()) : NaN;
  if (!(minutes >= 1 && minutes <= MAX_BREAK_MINUTES))
    errors.break_threshold_minutes = `Use 1 to ${MAX_BREAK_MINUTES} minutes.`;
  if (Object.keys(errors).length || !start || !end) return { errors };
  return {
    errors,
    body: { name, days_of_week: days, start_time: start, end_time: end, zone: draft.zone, break_threshold_minutes: minutes },
  };
}

/** Every shift, active first, then by start time and name. */
export async function fetchShifts(): Promise<Shift[]> {
  const list = asList(await api.get<Shift[]>('v1/shifts/'));
  return list.sort(
    (a, b) =>
      Number(b.is_active) - Number(a.is_active) || a.start_time.localeCompare(b.start_time) || a.name.localeCompare(b.name),
  );
}

/** Zones a shift can be set for (the server refuses inactive zones). */
export async function fetchShiftZones(): Promise<Zone[]> {
  const list = asList(await api.get<Zone[]>('v1/zones/?is_active=true'));
  return list.filter((z) => z.is_active).sort((a, b) => a.name.localeCompare(b.name));
}

export function createShift(body: ShiftBody): Promise<Shift> {
  return api.post<Shift>('v1/shifts/', body);
}

export function updateShift(id: number, body: Partial<ShiftBody>): Promise<Shift> {
  return api.patch<Shift>(`v1/shifts/${id}/`, body);
}

/** Deactivate (``false``) or reactivate a shift; a deactivated shift is kept but has no effect. */
export function setShiftActive(id: number, isActive: boolean): Promise<Shift> {
  return api.patch<Shift>(`v1/shifts/${id}/`, { is_active: isActive });
}
