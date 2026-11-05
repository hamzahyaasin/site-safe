import { createContext, ReactNode, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';

import { api } from '@/lib/api';
import { presentLiveAlert, setLiveBannersCover } from '@/lib/liveAlerts';
import { getItem, KEYS, setItem } from '@/lib/storage';
import type { Alert } from '@/lib/types';
import { useLive } from './Live';
import { useSession } from './Session';

// Several alerts in quick succession (a resolve-all, a reconnect) refetch the count once.
const COUNT_DEBOUNCE_MS = 800;
// Alert ids already announced, so a repeated alert_created never banners twice.
const ANNOUNCED_LIMIT = 200;

interface LiveAlertsValue {
  /** Open (unresolved) alerts on the site, or null until first loaded. */
  openCount: number | null;
  /** Open alerts of Critical severity. */
  criticalCount: number;
  /** This device's setting: banner, sound and vibration for each new alert while the app is open. */
  bannersEnabled: boolean;
  setBannersEnabled: (value: boolean) => Promise<void>;
}

const LiveAlertsContext = createContext<LiveAlertsValue | null>(null);

/**
 * Makes new alerts noticeable while the app is open, wherever the user is
 * in it: each alert_created on the live socket becomes a notification banner
 * with sound and vibration (Critical ones vibrate longer), and the open-alert
 * count is kept for the Alerts tab badge. Works in Expo Go, where Firebase
 * pushes cannot arrive; with pushes set up, a push is hidden while the socket
 * has already announced its alert (lib/liveAlerts.ts).
 */
export function LiveAlertsProvider({ children }: { children: ReactNode }) {
  const { signedIn, notificationsAllowed } = useSession();
  const { status, subscribe } = useLive();
  const [openCount, setOpenCount] = useState<number | null>(null);
  const [criticalCount, setCriticalCount] = useState(0);
  const [bannersEnabled, setBannersEnabledState] = useState(true);
  const announced = useRef<number[]>([]);
  const countTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    getItem(KEYS.liveBanners).then(
      (value) => setBannersEnabledState(value !== '0'),
      () => undefined,
    );
  }, []);

  const setBannersEnabled = useCallback(async (value: boolean) => {
    setBannersEnabledState(value);
    await setItem(KEYS.liveBanners, value ? '1' : '0');
  }, []);

  const announce = bannersEnabled && notificationsAllowed === true;

  useEffect(() => {
    setLiveBannersCover(announce && status === 'live');
  }, [announce, status]);

  const loadCount = useCallback(async () => {
    try {
      const stats = await api.get<{ unresolved_alerts: number; critical_alerts: number }>('dashboard/stats/');
      setOpenCount(stats.unresolved_alerts);
      setCriticalCount(stats.critical_alerts);
    } catch {
      // keep the last count; the next event or reconnect tries again
    }
  }, []);

  const scheduleCount = useCallback(() => {
    if (countTimer.current) clearTimeout(countTimer.current);
    countTimer.current = setTimeout(loadCount, COUNT_DEBOUNCE_MS);
  }, [loadCount]);

  useEffect(() => {
    if (!signedIn) return undefined;
    // Deferred so the load's state updates happen outside the effect body.
    const t = setTimeout(loadCount, 0);
    return () => {
      clearTimeout(t);
      if (countTimer.current) clearTimeout(countTimer.current);
    };
  }, [signedIn, loadCount]);

  useEffect(
    () =>
      subscribe((event, payload) => {
        if (event === 'alert_created') {
          const alert = payload as Alert;
          if (announce && alert?.id && !alert.is_resolved && !announced.current.includes(alert.id)) {
            announced.current = [...announced.current.slice(1 - ANNOUNCED_LIMIT), alert.id];
            presentLiveAlert(alert).catch(() => undefined);
          }
          scheduleCount();
        } else if (event === 'alert_updated' || event === 'alert_resolved' || event === 'resync') {
          scheduleCount();
        }
      }),
    [subscribe, announce, scheduleCount],
  );

  const value = useMemo(
    () => ({
      openCount: signedIn ? openCount : null,
      criticalCount: signedIn ? criticalCount : 0,
      bannersEnabled,
      setBannersEnabled,
    }),
    [signedIn, openCount, criticalCount, bannersEnabled, setBannersEnabled],
  );
  return <LiveAlertsContext.Provider value={value}>{children}</LiveAlertsContext.Provider>;
}

export function useLiveAlerts() {
  const ctx = useContext(LiveAlertsContext);
  if (!ctx) throw new Error('useLiveAlerts must be used inside LiveAlertsProvider');
  return ctx;
}
