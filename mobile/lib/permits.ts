import { api, asList } from './api';
import { combineDayTime, dayLabel, localDay, localTime, shiftDay } from './dates';
import type { Zone } from './types';

/** A hot-work permit from /api/v1/hot-work-permits/. */
export interface HotWorkPermit {
  id: number;
  zone: number;
  zone_name: string;
  description: string;
  starts_at: string;
  ends_at: string;
  is_active: boolean;
  issued_by_email: string | null;
  created_at: string;
  revoked_at: string | null;
}

/** The server's limit (HotWorkPermitSerializer.MAX_DURATION). */
export const MAX_PERMIT_HOURS = 12;

export type PermitStatus = 'active' | 'upcoming' | 'expired' | 'revoked';

export function permitStatus(p: HotWorkPermit, now = Date.now()): PermitStatus {
  if (p.revoked_at) return 'revoked';
  if (new Date(p.ends_at).getTime() <= now) return 'expired';
  if (new Date(p.starts_at).getTime() > now) return 'upcoming';
  return 'active';
}

/** What the issue form holds: local day (YYYY-MM-DD) and time (HH:MM) for each end. */
export interface PermitDraft {
  zone: number | null;
  description: string;
  startDay: string;
  startTime: string;
  endDay: string;
  endTime: string;
}

export interface PermitBody {
  zone: number;
  description: string;
  starts_at: string;
  ends_at: string;
}

export type PermitErrors = Partial<Record<'zone' | 'description' | 'starts_at' | 'ends_at', string>>;

/** A draft starting now and running two hours. */
export function newDraft(now = new Date()): PermitDraft {
  const end = new Date(now.getTime() + 2 * 3600 * 1000);
  return {
    zone: null,
    description: '',
    startDay: localDay(now),
    startTime: localTime(now),
    endDay: localDay(end),
    endTime: localTime(end),
  };
}

/** Set the draft's end ``hours`` after its start (when the start is valid). */
export function withDuration(draft: PermitDraft, hours: number): PermitDraft {
  const start = combineDayTime(draft.startDay, draft.startTime);
  if (!start) return draft;
  const end = new Date(start.getTime() + hours * 3600 * 1000);
  return { ...draft, endDay: localDay(end), endTime: localTime(end) };
}

/**
 * Check a draft the way the server will (HotWorkPermitSerializer) so most
 * mistakes are caught before sending; the server's own errors are still
 * shown if it disagrees. Returns the request body when the draft is valid.
 */
export function validatePermit(draft: PermitDraft, now = Date.now()): { errors: PermitErrors; body?: PermitBody } {
  const errors: PermitErrors = {};
  if (draft.zone == null) errors.zone = 'Choose the zone where the hot work happens.';
  const description = draft.description.trim();
  if (!description) errors.description = "Describe the hot work, e.g. 'Welding level 3 beams'.";
  else if (description.length > 200) errors.description = 'Keep the description to 200 characters.';
  const start = combineDayTime(draft.startDay, draft.startTime);
  const end = combineDayTime(draft.endDay, draft.endTime);
  if (!start) errors.starts_at = 'Enter the start time as HH:MM (24-hour).';
  if (!end) errors.ends_at = 'Enter the end time as HH:MM (24-hour).';
  if (start && end) {
    if (end <= start) errors.ends_at = 'End must be after start.';
    else if (end.getTime() - start.getTime() > MAX_PERMIT_HOURS * 3600 * 1000)
      errors.ends_at = `A permit can cover at most ${MAX_PERMIT_HOURS} hours.`;
    else if (end.getTime() <= now) errors.ends_at = 'This permit would already have expired.';
  }
  if (Object.keys(errors).length || !start || !end || draft.zone == null) return { errors };
  return { errors, body: { zone: draft.zone, description, starts_at: start.toISOString(), ends_at: end.toISOString() } };
}

/** Day choices for the form: today and the next ``count - 1`` days. */
export function dayOptions(today = localDay(), count = 7): { value: string; label: string }[] {
  return Array.from({ length: count }, (_, i) => {
    const value = shiftDay(today, i);
    return { value, label: dayLabel(value, today) };
  });
}

/** Permits that are active now or still to come, not revoked. */
export async function fetchCurrentPermits(): Promise<HotWorkPermit[]> {
  const list = asList(await api.get<HotWorkPermit[]>('v1/hot-work-permits/?state=current'));
  return list.sort((a, b) => new Date(a.starts_at).getTime() - new Date(b.starts_at).getTime());
}

/** Zones a permit can be issued for (the server refuses inactive zones). */
export async function fetchPermitZones(): Promise<Zone[]> {
  const list = asList(await api.get<Zone[]>('v1/zones/?is_active=true'));
  return list.filter((z) => z.is_active).sort((a, b) => a.name.localeCompare(b.name));
}

export function issuePermit(body: PermitBody): Promise<HotWorkPermit> {
  return api.post<HotWorkPermit>('v1/hot-work-permits/', body);
}

export function revokePermit(id: number): Promise<HotWorkPermit> {
  return api.post<HotWorkPermit>(`v1/hot-work-permits/${id}/revoke/`);
}
