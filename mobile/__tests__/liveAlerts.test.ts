import { foregroundBehavior, liveAlertContent, setLiveBannersCover } from '@/lib/liveAlerts';
import type { Alert } from '@/lib/types';

jest.mock('expo-notifications', () => ({}));

const alert = (over: Partial<Alert> = {}): Alert =>
  ({
    id: 7,
    alert_type: 'PPE_VIOLATION',
    severity: 'HIGH',
    source: 'AI_CAMERA',
    worker_name: null,
    zone: null,
    zone_name: null,
    camera_id: 'CAM-01',
    description: 'No helmet',
    is_resolved: false,
    ...over,
  }) as Alert;

const notification = (trigger: unknown) => ({ request: { trigger } }) as any;

afterEach(() => setLiveBannersCover(false));

test('a banner names the alert, its severity, who and which camera, and opens the alert', () => {
  const content = liveAlertContent(alert({ worker_name: 'Hamza Hussain' }));
  expect(content.title).toBe('PPE violation · High');
  expect(content.body).toBe('Hamza Hussain · CAM-01\nNo helmet');
  expect(content.data).toEqual({ alert_id: 7 });
  expect(content.priority).toBe('high');
});

test('a zone gas alert names the zone; critical alerts get max priority; simulated ones say so', () => {
  const content = liveAlertContent(
    alert({ alert_type: 'GAS', severity: 'CRITICAL', zone: 2, zone_name: 'North', camera_id: '', description: '', source: 'SIMULATED' }),
  );
  expect(content.title).toBe('Gas · Critical (simulated)');
  expect(content.body).toBe('North (zone)');
  expect(content.priority).toBe('max');
});

test('a push is hidden only while live banners already cover it', () => {
  const push = notification({ type: 'push' });
  expect(foregroundBehavior(push).shouldShowBanner).toBe(true);
  setLiveBannersCover(true);
  expect(foregroundBehavior(push)).toEqual({
    shouldShowBanner: false,
    shouldShowList: false,
    shouldPlaySound: false,
    shouldSetBadge: false,
  });
});

test('a live banner (local notification) is always shown with sound', () => {
  setLiveBannersCover(true);
  const local = foregroundBehavior(notification(null));
  expect(local.shouldShowBanner).toBe(true);
  expect(local.shouldPlaySound).toBe(true);
  expect(foregroundBehavior(notification({ channelId: 'critical-alerts' })).shouldShowBanner).toBe(true);
});
