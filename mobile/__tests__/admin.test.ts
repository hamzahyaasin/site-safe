import { describeBreak, fetchTimeline, fetchWorkerAlerts, alertOnDay, intervalSpan } from '@/lib/activity';
import {
  canDisable,
  describeRoles,
  fetchAlertRules,
  groupRules,
  hasThreshold,
  parseThreshold,
  toggleRole,
  updateAlertRule,
  type AlertRule,
} from '@/lib/alertRules';
import { api, ApiError, fieldErrors } from '@/lib/api';
import { combineDayTime, dayLabel, formatMinutes, shiftDay } from '@/lib/dates';
import {
  dayOptions,
  fetchCurrentPermits,
  fetchPermitZones,
  issuePermit,
  newDraft,
  permitStatus,
  revokePermit,
  validatePermit,
  withDuration,
  type HotWorkPermit,
  type PermitDraft,
} from '@/lib/permits';
import { adminRouteAllowed, adminSections, canIssuePermits, canViewActivity, isAdmin } from '@/lib/roles';
import type { Alert } from '@/lib/types';

jest.mock('@/lib/storage', () => ({ KEYS: {}, getItem: jest.fn(), setItem: jest.fn(), removeItem: jest.fn() }));
jest.mock('@/lib/api', () => {
  const actual = jest.requireActual('@/lib/api');
  return { ...actual, api: { get: jest.fn(), post: jest.fn(), patch: jest.fn() } };
});

const mockApi = api as unknown as { get: jest.Mock; post: jest.Mock; patch: jest.Mock };

beforeEach(() => {
  jest.clearAllMocks();
});

describe('role gating mirrors the API permissions', () => {
  test('Admins see every administration section', () => {
    expect(adminSections('ADMIN').map((s) => s.route)).toEqual(['alert-rules', 'permits', 'shifts']);
    expect(adminSections('ADMIN').map((s) => s.href)).toEqual(['/admin/alert-rules', '/admin/permits', '/admin/shifts']);
  });

  test('Safety Officers only manage permits (alert-config and shifts are ReadOnlyOrAdmin)', () => {
    expect(adminSections('SAFETY_OFFICER').map((s) => s.route)).toEqual(['permits']);
    expect(adminRouteAllowed('SAFETY_OFFICER', 'index')).toBe(true);
    expect(adminRouteAllowed('SAFETY_OFFICER', 'alert-rules')).toBe(false);
    expect(adminRouteAllowed('SAFETY_OFFICER', 'shifts')).toBe(false);
    expect(canIssuePermits('SAFETY_OFFICER')).toBe(true);
  });

  test('Viewers and signed-out users see none of it', () => {
    for (const role of ['VIEWER', null, undefined, 'SOMETHING_ELSE']) {
      expect(adminSections(role)).toEqual([]);
      for (const route of ['index', 'alert-rules', 'permits', 'shifts']) {
        expect(adminRouteAllowed(role, route)).toBe(false);
      }
      expect(canIssuePermits(role)).toBe(false);
      expect(canViewActivity(role)).toBe(false);
    }
  });

  test('unknown admin routes are refused even for Admins', () => {
    expect(adminRouteAllowed('ADMIN', 'users')).toBe(false);
    expect(isAdmin('ADMIN')).toBe(true);
    expect(canViewActivity('ADMIN')).toBe(true);
    expect(canViewActivity('SAFETY_OFFICER')).toBe(true);
  });
});

const rule = (over: Partial<AlertRule>): AlertRule => ({
  id: 1,
  zone: null,
  zone_name: 'Global',
  alert_type: 'FALL',
  is_enabled: true,
  threshold_seconds: 300,
  notify_email: true,
  notify_push: true,
  notify_roles: [],
  updated_at: '2026-11-06T09:00:00Z',
  ...over,
});

describe('alert rules', () => {
  test('SOS, fire and gas cannot be disabled', () => {
    expect(['SOS', 'FIRE', 'GAS'].map(canDisable)).toEqual([false, false, false]);
    expect(canDisable('PPE_VIOLATION')).toBe(true);
  });

  test('only inactivity has an editable threshold', () => {
    expect(hasThreshold('INACTIVITY')).toBe(true);
    expect(hasThreshold('FALL')).toBe(false);
  });

  test('threshold must be a whole number of seconds, zero or more', () => {
    expect(parseThreshold(' 90 ')).toEqual({ value: 90 });
    expect(parseThreshold('0')).toEqual({ value: 0 });
    for (const bad of ['', '-5', '1.5', 'abc', '99999999999']) {
      expect(parseThreshold(bad)).toHaveProperty('error');
    }
  });

  test('groups global rules with their zone overrides, life-safety types first', () => {
    const groups = groupRules([
      rule({ id: 1, alert_type: 'PPE_VIOLATION' }),
      rule({ id: 2, alert_type: 'PPE_VIOLATION', zone: 4, zone_name: 'Roof' }),
      rule({ id: 3, alert_type: 'PPE_VIOLATION', zone: 5, zone_name: 'Basement' }),
      rule({ id: 4, alert_type: 'SOS' }),
      rule({ id: 5, alert_type: 'INACTIVITY' }),
    ]);
    expect(groups.map((g) => g.alertType)).toEqual(['SOS', 'PPE_VIOLATION', 'INACTIVITY']);
    expect(groups[1].global?.id).toBe(1);
    expect(groups[1].overrides.map((r) => r.zone_name)).toEqual(['Basement', 'Roof']);
  });

  test('a zone override without a global rule is still listed', () => {
    const [g] = groupRules([rule({ id: 9, zone: 2, zone_name: 'Bay 1' })]);
    expect(g.global).toBeNull();
    expect(g.overrides).toHaveLength(1);
  });

  test('toggling roles narrows from every role and never leaves nobody', () => {
    expect(toggleRole([], 'ADMIN')).toEqual(['ADMIN']);
    expect(toggleRole(['ADMIN'], 'SAFETY_OFFICER')).toEqual(['ADMIN', 'SAFETY_OFFICER']);
    expect(toggleRole(['SAFETY_OFFICER', 'ADMIN'], 'VIEWER')).toEqual(['ADMIN', 'SAFETY_OFFICER', 'VIEWER']);
    // Removing the last role means every role again, not nobody.
    expect(toggleRole(['ADMIN'], 'ADMIN')).toEqual([]);
    expect(toggleRole(undefined, 'VIEWER')).toEqual(['VIEWER']);
  });

  test('describes who is notified', () => {
    expect(describeRoles([])).toBe('Every role');
    expect(describeRoles(undefined)).toBe('Every role');
    expect(describeRoles(['SAFETY_OFFICER', 'ADMIN'])).toBe('Admin, Safety Officer');
  });

  test('loads and saves rules through /api/v1/alert-config/', async () => {
    mockApi.get.mockResolvedValueOnce({ results: [rule({})] });
    await expect(fetchAlertRules()).resolves.toHaveLength(1);
    expect(mockApi.get).toHaveBeenCalledWith('v1/alert-config/');

    mockApi.patch.mockResolvedValueOnce(rule({ notify_roles: ['ADMIN'] }));
    await updateAlertRule(7, { notify_roles: ['ADMIN'] });
    expect(mockApi.patch).toHaveBeenCalledWith('v1/alert-config/7/', { notify_roles: ['ADMIN'] });
  });
});

describe('server validation errors', () => {
  test('field errors map to their inputs; detail goes to the form', () => {
    const err = new ApiError(400, { ends_at: ['A permit can cover at most 12 hours.'], zone: ['Pick one.'] });
    expect(fieldErrors(err)).toEqual({ ends_at: 'A permit can cover at most 12 hours.', zone: 'Pick one.' });
    expect(fieldErrors(new ApiError(400, { is_enabled: 'Fire alerts cannot be disabled.' }))).toEqual({
      is_enabled: 'Fire alerts cannot be disabled.',
    });
    expect(fieldErrors(new ApiError(403, { detail: 'This configuration can only be changed by an Admin.' }))).toEqual({
      form: 'This configuration can only be changed by an Admin.',
    });
    expect(fieldErrors(new ApiError(400, { non_field_errors: ['Clash.'] }))).toEqual({ form: 'Clash.' });
  });

  test('non-API failures and empty bodies still give a message', () => {
    expect(fieldErrors(new Error('Network request failed'))).toEqual({ form: 'Network request failed' });
    expect(fieldErrors(new ApiError(500, null))).toEqual({ form: 'Request failed (500)' });
  });
});

describe('dates', () => {
  test('combines a local day and HH:MM, refusing impossible values', () => {
    const d = combineDayTime('2026-11-06', '14:30');
    expect(d && [d.getFullYear(), d.getMonth(), d.getDate(), d.getHours(), d.getMinutes()]).toEqual([2026, 10, 6, 14, 30]);
    expect(combineDayTime('2026-11-06', '24:00')).toBeNull();
    expect(combineDayTime('2026-11-06', '9.30')).toBeNull();
    expect(combineDayTime('2026-02-30', '09:00')).toBeNull();
  });

  test('shifts days across month ends and labels them', () => {
    expect(shiftDay('2026-10-31', 1)).toBe('2026-11-01');
    expect(shiftDay('2026-03-01', -1)).toBe('2026-02-28');
    expect(dayLabel('2026-11-06', '2026-11-06')).toBe('Today');
    expect(dayLabel('2026-11-05', '2026-11-06')).toBe('Yesterday');
    expect(dayLabel('2026-11-07', '2026-11-06')).toBe('Tomorrow');
  });

  test('formats minutes', () => {
    expect(formatMinutes(45.4)).toBe('45 min');
    expect(formatMinutes(125)).toBe('2 h 05 min');
    expect(formatMinutes(null)).toBeNull();
  });
});

describe('hot-work permits', () => {
  const NOW = new Date(2026, 10, 6, 10, 0).getTime();
  const draft = (over: Partial<PermitDraft> = {}): PermitDraft => ({
    zone: 3,
    description: '  Welding level 3 beams ',
    startDay: '2026-11-06',
    startTime: '10:00',
    endDay: '2026-11-06',
    endTime: '12:00',
    ...over,
  });

  test('a valid draft becomes the request body', () => {
    const { errors, body } = validatePermit(draft(), NOW);
    expect(errors).toEqual({});
    expect(body).toEqual({
      zone: 3,
      description: 'Welding level 3 beams',
      starts_at: new Date(2026, 10, 6, 10, 0).toISOString(),
      ends_at: new Date(2026, 10, 6, 12, 0).toISOString(),
    });
  });

  test('requires a zone and a description', () => {
    const { errors, body } = validatePermit(draft({ zone: null, description: '  ' }), NOW);
    expect(body).toBeUndefined();
    expect(Object.keys(errors).sort()).toEqual(['description', 'zone']);
  });

  test('mirrors the server rules on start and end', () => {
    expect(validatePermit(draft({ endTime: '09:00' }), NOW).errors.ends_at).toBe('End must be after start.');
    expect(validatePermit(draft({ endDay: '2026-11-07', endTime: '10:01' }), NOW).errors.ends_at).toBe(
      'A permit can cover at most 12 hours.',
    );
    expect(validatePermit(draft({ startTime: '07:00', endTime: '09:00' }), NOW).errors.ends_at).toBe(
      'This permit would already have expired.',
    );
    expect(validatePermit(draft({ startTime: '7am' }), NOW).errors.starts_at).toMatch(/HH:MM/);
  });

  test('a permit may run past midnight up to 12 hours', () => {
    const { body } = validatePermit(
      draft({ startDay: '2026-11-06', startTime: '20:00', endDay: '2026-11-07', endTime: '08:00' }),
      NOW,
    );
    expect(body).toBeDefined();
  });

  test('duration shortcuts set the end from the start', () => {
    const next = withDuration(draft({ startTime: '22:00' }), 4);
    expect([next.endDay, next.endTime]).toEqual(['2026-11-07', '02:00']);
    // An invalid start leaves the draft as it was.
    const bad = draft({ startTime: 'x' });
    expect(withDuration(bad, 2)).toBe(bad);
  });

  test('a new draft starts now and runs two hours', () => {
    const d = newDraft(new Date(2026, 10, 6, 23, 15));
    expect(d).toMatchObject({ startDay: '2026-11-06', startTime: '23:15', endDay: '2026-11-07', endTime: '01:15', zone: null });
  });

  test('offers today and the following days', () => {
    const days = dayOptions('2026-11-06', 3);
    expect(days.map((d) => d.value)).toEqual(['2026-11-06', '2026-11-07', '2026-11-08']);
    expect(days[0].label).toBe('Today');
    expect(days[1].label).toBe('Tomorrow');
  });

  test('status from the times and revocation', () => {
    const p = (over: Partial<HotWorkPermit>) =>
      ({ starts_at: '2026-11-06T09:00:00Z', ends_at: '2026-11-06T11:00:00Z', revoked_at: null, ...over }) as HotWorkPermit;
    const at = Date.parse('2026-11-06T10:00:00Z');
    expect(permitStatus(p({}), at)).toBe('active');
    expect(permitStatus(p({ starts_at: '2026-11-06T10:30:00Z' }), at)).toBe('upcoming');
    expect(permitStatus(p({ ends_at: '2026-11-06T10:00:00Z' }), at)).toBe('expired');
    expect(permitStatus(p({ revoked_at: '2026-11-06T09:30:00Z' }), at)).toBe('revoked');
  });

  test('API helpers use the permit and zone endpoints', async () => {
    mockApi.get.mockResolvedValueOnce([
      { id: 2, starts_at: '2026-11-06T12:00:00Z' },
      { id: 1, starts_at: '2026-11-06T09:00:00+00:00' },
    ]);
    expect((await fetchCurrentPermits()).map((p) => p.id)).toEqual([1, 2]);
    expect(mockApi.get).toHaveBeenLastCalledWith('v1/hot-work-permits/?state=current');

    mockApi.get.mockResolvedValueOnce([
      { id: 1, name: 'Roof', is_active: true },
      { id: 2, name: 'Old yard', is_active: false },
      { id: 3, name: 'Bay 1', is_active: true },
    ]);
    expect((await fetchPermitZones()).map((z) => z.name)).toEqual(['Bay 1', 'Roof']);
    expect(mockApi.get).toHaveBeenLastCalledWith('v1/zones/?is_active=true');

    const body = { zone: 1, description: 'Cutting', starts_at: 'a', ends_at: 'b' };
    await issuePermit(body);
    expect(mockApi.post).toHaveBeenLastCalledWith('v1/hot-work-permits/', body);
    await revokePermit(5);
    expect(mockApi.post).toHaveBeenLastCalledWith('v1/hot-work-permits/5/revoke/');
  });
});

describe('worker activity', () => {
  test('asks for the timeline of one worker and day in the phone time zone', async () => {
    mockApi.get.mockResolvedValueOnce({});
    await fetchTimeline(4, '2026-11-06', 'Asia/Karachi');
    expect(mockApi.get).toHaveBeenCalledWith('v1/activity/timeline/?worker_id=4&date=2026-11-06&tz=Asia%2FKarachi');
  });

  test('leaves out the time zone when the phone cannot tell', async () => {
    mockApi.get.mockResolvedValueOnce({});
    await fetchTimeline(4, '2026-11-06', null);
    expect(mockApi.get).toHaveBeenCalledWith('v1/activity/timeline/?worker_id=4&date=2026-11-06');
  });

  test("the day's alerts are narrowed to the worker, newest first", async () => {
    mockApi.get.mockResolvedValueOnce([
      { id: 1, worker: 4, timestamp: '2026-11-06T08:00:00Z' },
      { id: 2, worker: 9, timestamp: '2026-11-06T09:00:00Z' },
      { id: 3, worker: 4, timestamp: '2026-11-06T10:00:00Z' },
      { id: 4, worker: null, timestamp: '2026-11-06T11:00:00Z' },
    ]);
    const alerts = await fetchWorkerAlerts(4, '2026-11-06', 'UTC');
    expect(alerts.map((a) => a.id)).toEqual([3, 1]);
    expect(mockApi.get).toHaveBeenCalledWith('alerts/?start_date=2026-11-06&end_date=2026-11-06&tz=UTC');
  });

  test('a live alert joins the view only for this worker and day', () => {
    const at = new Date(2026, 10, 6, 15, 0).toISOString();
    const alert = { worker: 4, timestamp: at } as Alert;
    expect(alertOnDay(alert, 4, '2026-11-06')).toBe(true);
    expect(alertOnDay(alert, 5, '2026-11-06')).toBe(false);
    expect(alertOnDay(alert, 4, '2026-11-05')).toBe(false);
  });

  test('places intervals on the day bar, clipped to the day', () => {
    const iso = (h: number, m = 0) => new Date(2026, 10, 6, h, m).toISOString();
    expect(intervalSpan('2026-11-06', { start: iso(6), end: iso(12) })).toEqual({ left: 0.25, width: 0.25 });
    const clipped = intervalSpan('2026-11-06', { start: new Date(2026, 10, 5, 22).toISOString(), end: iso(6) });
    expect(clipped).toEqual({ left: 0, width: 0.25 });
    expect(intervalSpan('2026-11-06', { start: iso(6), end: iso(6) })).toBeNull();
  });

  test('describes breaks by kind and shift', () => {
    const base = { start: 'a', end: 'b', open: false };
    expect(describeBreak({ ...base, kind: 'idle', shift_name: null })).toBe('Break (idle)');
    expect(describeBreak({ ...base, kind: 'away', shift_name: 'Day shift' })).toBe('Break (away) · Day shift');
    expect(describeBreak(base)).toBe('Break');
  });
});
