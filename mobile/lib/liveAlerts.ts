import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';

import { alertSubject, formatType, SEVERITY_COLOR } from './format';
import type { Alert } from './types';

// Must match ANDROID_CHANNEL_ID in backend/sitesafe/notifications.py.
export const ANDROID_CHANNEL_ID = 'safety-alerts';
// Critical alerts raised while the app is open get their own channel, so on
// Android 8+ (where sound and vibration belong to the channel) they vibrate
// longer than the rest.
export const CRITICAL_CHANNEL_ID = 'critical-alerts';

const SEVERITY_LABEL: Record<Alert['severity'], string> = {
  CRITICAL: 'Critical',
  HIGH: 'High',
  MEDIUM: 'Medium',
  LOW: 'Low',
};

/** Create the Android notification channels. On Android 13+ they must exist before the permission prompt. */
export async function ensureAlertChannels(): Promise<void> {
  if (Platform.OS !== 'android') return;
  await Notifications.setNotificationChannelAsync(ANDROID_CHANNEL_ID, {
    name: 'Safety alerts',
    // eslint-disable-next-line import/namespace -- re-exported enum the import plugin cannot see
    importance: Notifications.AndroidImportance.MAX,
    vibrationPattern: [0, 400, 200, 400],
    lightColor: '#ef4444',
  });
  await Notifications.setNotificationChannelAsync(CRITICAL_CHANNEL_ID, {
    name: 'Critical safety alerts',
    // eslint-disable-next-line import/namespace -- re-exported enum the import plugin cannot see
    importance: Notifications.AndroidImportance.MAX,
    vibrationPattern: [0, 700, 250, 700, 250, 700],
    lightColor: '#ef4444',
  });
}

/**
 * Ask once for permission to show notifications. Live alerts use it while
 * the app is open; pushes use it while it is closed. Returns whether it was
 * granted, or null where the app cannot show notifications (the web build).
 */
export async function prepareLiveAlerts(): Promise<boolean | null> {
  if (Platform.OS === 'web') return null;
  await ensureAlertChannels();
  let { status } = await Notifications.getPermissionsAsync();
  if (status !== 'granted') {
    ({ status } = await Notifications.requestPermissionsAsync());
  }
  return status === 'granted';
}

/** The banner for one alert: what happened and how severe as the title; who or where, and which camera, as the body. */
export function liveAlertContent(alert: Alert): Notifications.NotificationContentInput {
  const where = [alertSubject(alert)];
  if (alert.zone_name && !alert.zone) where.push(alert.zone_name);
  if (alert.camera_id) where.push(alert.camera_id);
  const body = alert.description ? `${where.join(' · ')}\n${alert.description}` : where.join(' · ');
  const simulated = alert.source === 'SIMULATED' ? ' (simulated)' : '';
  return {
    title: `${formatType(alert.alert_type)} · ${SEVERITY_LABEL[alert.severity] ?? alert.severity}${simulated}`,
    body,
    data: { alert_id: alert.id },
    sound: 'default',
    color: SEVERITY_COLOR[alert.severity],
    priority: alert.severity === 'CRITICAL' ? 'max' : 'high',
  };
}

/**
 * Whether an alert_created should get a banner: a new, open alert not yet
 * announced. Fire or smoke covered by hot work is listed but not announced,
 * matching the server, which sends no push or e-mail for it.
 */
export function shouldAnnounce(alert: Alert | null | undefined, announced: readonly number[]): boolean {
  if (!alert?.id || alert.is_resolved || alert.hot_work_covered) return false;
  return !announced.includes(alert.id);
}

/** The note shown on an alert covered by hot work, or null. */
export function hotWorkNote(alert: Pick<Alert, 'hot_work_covered' | 'hot_work_permit'>): string | null {
  if (!alert.hot_work_covered) return null;
  return alert.hot_work_permit
    ? `Covered by hot-work permit #${alert.hot_work_permit} · not notified`
    : 'Covered by the zone’s hot-work tag · not notified';
}

/** Show a banner, with sound and vibration, for an alert that just arrived over the live socket. */
export async function presentLiveAlert(alert: Alert): Promise<void> {
  const channelId = alert.severity === 'CRITICAL' ? CRITICAL_CHANNEL_ID : ANDROID_CHANNEL_ID;
  await Notifications.scheduleNotificationAsync({
    content: liveAlertContent(alert),
    trigger: Platform.OS === 'android' ? { channelId } : null,
  });
}

// While the app is open and its live socket is connected, each new alert
// already gets a banner from presentLiveAlert, so a push for the same alert
// would be a second one. The LiveAlerts provider keeps this up to date.
let liveBannersCover = false;

export function setLiveBannersCover(value: boolean) {
  liveBannersCover = value;
}

/**
 * How to present a notification that arrives while the app is open: pushes
 * are hidden while live banners cover them, everything else is shown.
 */
export function foregroundBehavior(notification: Notifications.Notification): Notifications.NotificationBehavior {
  const isPush = (notification.request.trigger as { type?: string } | null)?.type === 'push';
  const show = !(isPush && liveBannersCover);
  return { shouldShowBanner: show, shouldShowList: show, shouldPlaySound: show, shouldSetBadge: false };
}
