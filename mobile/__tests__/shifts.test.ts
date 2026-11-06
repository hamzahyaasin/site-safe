import { api } from '@/lib/api';
import {
  createShift,
  daysLabel,
  draftFrom,
  fetchShifts,
  fetchShiftZones,
  newDraft,
  parseTime,
  setShiftActive,
  timesLabel,
  updateShift,
  validateShift,
  type Shift,
} from '@/lib/shifts';

jest.mock('@/lib/storage', () => ({
  KEYS: { server: 's', access: 'a', refresh: 'r', email: 'e', pushToken: 'p' },
  getItem: jest.fn(async (k: string) => ({ s: 'http://h/api/', a: 'TOKEN' })[k] ?? null),
  setItem: jest.fn(async () => undefined),
  removeItem: jest.fn(async () => undefined),
}));

function json(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: async () => body } as Response);
}

const shift = (over: Partial<Shift> = {}): Shift => ({
  id: 1,
  name: 'Day',
  days_of_week: [0, 1, 2, 3, 4],
  start_time: '08:00:00',
  end_time: '17:00:00',
  zone: null,
  zone_name: null,
  break_threshold_minutes: 15,
  is_active: true,
  crosses_midnight: false,
  duration_minutes: 540,
  is_running: false,
  timezone: 'Asia/Karachi',
  created_at: '2026-11-01T00:00:00Z',
  updated_at: '2026-11-01T00:00:00Z',
  ...over,
});

beforeAll(async () => {
  await api.load();
});

beforeEach(() => {
  globalThis.fetch = jest.fn() as unknown as typeof fetch;
});

const call = (i = 0) => {
  const [url, init] = (fetch as jest.Mock).mock.calls[i] as [string, RequestInit];
  return { url, method: init.method ?? 'GET', body: init.body ? JSON.parse(String(init.body)) : undefined };
};

test('days collapse into ranges', () => {
  expect(daysLabel([0, 1, 2, 3, 4])).toBe('Mon–Fri');
  expect(daysLabel([5, 6])).toBe('Sat, Sun');
  expect(daysLabel([4, 0, 1, 2])).toBe('Mon–Wed, Fri');
  expect(daysLabel([0, 1, 2, 3, 4, 5, 6])).toBe('Every day');
  expect(daysLabel([])).toBe('No days');
});

test('times are parsed as 24-hour HH:MM', () => {
  expect(parseTime('7:05')).toBe('07:05');
  expect(parseTime(' 22:00:00 ')).toBe('22:00');
  expect(parseTime('24:00')).toBeNull();
  expect(parseTime('12:60')).toBeNull();
  expect(parseTime('noon')).toBeNull();
});

test('overnight and 24-hour shifts are described as the server treats them', () => {
  expect(timesLabel(shift())).toBe('08:00–17:00');
  expect(timesLabel(shift({ start_time: '22:00:00', end_time: '06:00:00' }))).toBe('22:00–06:00 (ends next day)');
  expect(timesLabel(shift({ start_time: '06:00:00', end_time: '06:00:00' }))).toBe('06:00–06:00 (24 hours)');
});

test('validation catches what the server would refuse and builds the body', () => {
  const bad = validateShift({ name: ' ', days: [], startTime: '25:00', endTime: '6', zone: null, breakMinutes: '0' });
  expect(bad.body).toBeUndefined();
  expect(Object.keys(bad.errors).sort()).toEqual(
    ['break_threshold_minutes', 'days_of_week', 'end_time', 'name', 'start_time'].sort(),
  );
  expect(validateShift({ ...newDraft(), name: 'Night', breakMinutes: '241' }).errors.break_threshold_minutes).toBeTruthy();
  const ok = validateShift({ name: ' Night ', days: [4, 0, 0], startTime: '22:00', endTime: '6:00', zone: 3, breakMinutes: '20' });
  expect(ok.body).toEqual({
    name: 'Night',
    days_of_week: [0, 4],
    start_time: '22:00',
    end_time: '06:00',
    zone: 3,
    break_threshold_minutes: 20,
  });
});

test('editing starts from the saved shift', () => {
  expect(draftFrom(shift({ zone: 2, break_threshold_minutes: 30 }))).toEqual({
    name: 'Day',
    days: [0, 1, 2, 3, 4],
    startTime: '08:00',
    endTime: '17:00',
    zone: 2,
    breakMinutes: '30',
  });
});

test('lists shifts active first, then by start time', async () => {
  (fetch as jest.Mock).mockReturnValueOnce(
    json(200, [
      shift({ id: 1, is_active: false, start_time: '06:00:00' }),
      shift({ id: 2, start_time: '22:00:00' }),
      shift({ id: 3, start_time: '08:00:00' }),
    ]),
  );
  expect((await fetchShifts()).map((s) => s.id)).toEqual([3, 2, 1]);
  expect(call()).toMatchObject({ url: 'http://h/api/v1/shifts/', method: 'GET' });
});

test('zones for a shift are the active ones', async () => {
  (fetch as jest.Mock).mockReturnValueOnce(
    json(200, [
      { id: 2, name: 'Yard', is_active: true },
      { id: 1, name: 'Bay', is_active: true },
      { id: 3, name: 'Old', is_active: false },
    ]),
  );
  expect((await fetchShiftZones()).map((z) => z.name)).toEqual(['Bay', 'Yard']);
  expect(call().url).toBe('http://h/api/v1/zones/?is_active=true');
});

test('create, edit, deactivate and reactivate send the right requests', async () => {
  (fetch as jest.Mock).mockImplementation(() => json(200, shift()));
  const body = { name: 'Day', days_of_week: [0], start_time: '08:00', end_time: '17:00', zone: null, break_threshold_minutes: 15 };
  await createShift(body);
  await updateShift(4, { name: 'Early' });
  await setShiftActive(4, false);
  await setShiftActive(4, true);
  expect(call(0)).toEqual({ url: 'http://h/api/v1/shifts/', method: 'POST', body });
  expect(call(1)).toEqual({ url: 'http://h/api/v1/shifts/4/', method: 'PATCH', body: { name: 'Early' } });
  expect(call(2)).toEqual({ url: 'http://h/api/v1/shifts/4/', method: 'PATCH', body: { is_active: false } });
  expect(call(3)).toEqual({ url: 'http://h/api/v1/shifts/4/', method: 'PATCH', body: { is_active: true } });
});

test('a refused change surfaces the field error', async () => {
  (fetch as jest.Mock).mockReturnValueOnce(json(400, { zone: ['Shifts can only be set for active zones.'] }));
  await expect(updateShift(4, { zone: 9 })).rejects.toThrow('zone: Shifts can only be set for active zones.');
});
