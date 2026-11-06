import { Stack, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, RefreshControl, ScrollView, Text, View } from 'react-native';

import { DayTimeline, ZONE_COLORS, type Span, type Track } from '@/components/DayTimeline';
import { RoleGate } from '@/components/forms';
import { Badge, Card, ErrorText, Screen, styles } from '@/components/ui';
import { C } from '@/constants/theme';
import { useLive } from '@/context/Live';
import {
  alertOnDay,
  describeBreak,
  fetchTimeline,
  fetchWorkerAlerts,
  intervalMinutes,
  type Interval,
  type Timeline,
  type ZoneVisit,
} from '@/lib/activity';
import { api } from '@/lib/api';
import { clock, dayLabel, formatMinutes, localDay, shiftDay } from '@/lib/dates';
import { describeLocation, formatType, SEVERITY_COLOR, workerPresence } from '@/lib/format';
import { canViewActivity } from '@/lib/roles';
import type { Alert, Worker } from '@/lib/types';

const TONE = { good: C.good, bad: C.bad, muted: C.faint, alert: C.bad };
const COLORS = { shift: C.faint, onSite: C.good, idle: C.accent, breaks: '#60a5fa' };

export default function WorkerActivityScreen() {
  return (
    <RoleGate allow={canViewActivity}>
      <WorkerActivity />
    </RoleGate>
  );
}

/**
 * One worker's day for supervisors: time on site, breaks and idle periods,
 * zone history and the alerts raised against them, with a day selector.
 * Built from /api/v1/activity/timeline/ and the day's alerts.
 */
function WorkerActivity() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const workerId = Number(id);
  const router = useRouter();
  const { subscribe } = useLive();
  const [day, setDay] = useState(() => localDay());
  const [worker, setWorker] = useState<Worker | null>(null);
  const [timeline, setTimeline] = useState<Timeline | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const today = localDay();

  const load = useCallback(async () => {
    try {
      const [w, t, a] = await Promise.all([
        api.get<Worker>(`workers/${workerId}/`),
        fetchTimeline(workerId, day),
        fetchWorkerAlerts(workerId, day),
      ]);
      setWorker(w);
      setTimeline(t);
      setAlerts(a);
      setError('');
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, [workerId, day]);

  useEffect(() => {
    const t = setTimeout(load, 0);
    return () => clearTimeout(t);
  }, [load]);

  // Keep today's view current: new alerts for this worker, and their status.
  useEffect(
    () =>
      subscribe((event, payload) => {
        if (event === 'resync') void load();
        else if (event === 'worker_status_update' && payload?.id === workerId) setWorker(payload);
        else if ((event === 'alert_created' || event === 'alert_updated' || event === 'alert_resolved') && alertOnDay(payload, workerId, day)) {
          setAlerts((list) => (list.some((a) => a.id === payload.id) ? list.map((a) => (a.id === payload.id ? payload : a)) : [payload, ...list]));
        }
      }),
    [subscribe, load, workerId, day],
  );

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }, [load]);

  const changeDay = (next: string) => {
    setLoading(true);
    setTimeline(null);
    setAlerts([]);
    setDay(next);
  };

  const presence = worker ? workerPresence(worker) : null;

  return (
    <Screen>
      <Stack.Screen options={{ title: worker?.name ?? 'Worker' }} />
      <ScrollView
        contentContainerStyle={{ padding: 16, gap: 14 }}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={C.accent} />}>
        {worker ? (
          <Card style={{ gap: 4 }}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
              <Text style={styles.title}>{worker.name}</Text>
              {presence ? <Badge label={presence.label} color={TONE[presence.tone]} /> : null}
            </View>
            <Text style={styles.muted}>
              {[worker.role, worker.zone_name ? `assigned ${worker.zone_name}` : null].filter(Boolean).join(' · ') || '—'}
            </Text>
            {describeLocation(worker) ? <Text style={styles.faint}>{describeLocation(worker)}</Text> : null}
          </Card>
        ) : null}

        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
          <DayButton label="‹ Previous" onPress={() => changeDay(shiftDay(day, -1))} />
          <Text style={styles.title} accessibilityRole="header">
            {dayLabel(day, today)}
          </Text>
          <DayButton label="Next ›" disabled={day >= today} onPress={() => changeDay(shiftDay(day, 1))} />
        </View>
        {day !== today ? <DayButton label="Back to today" onPress={() => changeDay(today)} /> : null}

        {error ? <ErrorText>{error}</ErrorText> : null}
        {loading && !timeline ? <ActivityIndicator color={C.accent} style={{ marginTop: 16 }} /> : null}
        {timeline ? <TimelineView timeline={timeline} day={day} isToday={day === today} alertCount={alerts.length} /> : null}

        {timeline ? (
          <View style={{ gap: 8 }}>
            <Text style={styles.label}>Alerts and violations ({alerts.length})</Text>
            {alerts.length === 0 ? <Text style={styles.faint}>No alerts were raised against this worker on this day.</Text> : null}
            {alerts.map((a) => (
              <Pressable
                key={a.id}
                accessibilityRole="button"
                accessibilityLabel={`${formatType(a.alert_type)}, ${a.severity}`}
                onPress={() => router.push({ pathname: '/alert/[id]', params: { id: String(a.id) } })}
                style={({ pressed }) => [
                  styles.card,
                  { borderLeftWidth: 4, borderLeftColor: SEVERITY_COLOR[a.severity], gap: 4 },
                  pressed && { opacity: 0.7 },
                ]}>
                <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                  <Text style={styles.title}>{formatType(a.alert_type)}</Text>
                  <Badge label={a.severity} color={SEVERITY_COLOR[a.severity]} />
                </View>
                <Text style={styles.muted}>
                  {clock(a.timestamp)}
                  {a.zone_name ? ` · ${a.zone_name}` : ''}
                  {a.camera_id ? ` · ${a.camera_id}` : ''}
                </Text>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  {a.is_resolved ? <Badge label="Resolved" color={C.good} /> : <Badge label="Open" color={C.accent} />}
                  {a.source === 'SIMULATED' ? <Badge label="Simulated" color={C.faint} /> : null}
                </View>
              </Pressable>
            ))}
          </View>
        ) : null}
      </ScrollView>
    </Screen>
  );
}

function DayButton({ label, onPress, disabled }: { label: string; onPress: () => void; disabled?: boolean }) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      disabled={disabled}
      style={({ pressed }) => [{ paddingVertical: 8, paddingHorizontal: 4 }, (pressed || disabled) && { opacity: 0.4 }]}>
      <Text style={{ color: C.accent, fontSize: 14, fontWeight: '600' }}>{label}</Text>
    </Pressable>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <View style={[styles.card, { flexBasis: '30%', flexGrow: 1, padding: 10, gap: 2 }]}>
      <Text style={{ color: C.faint, fontSize: 10, fontWeight: '700', textTransform: 'uppercase' }}>{label}</Text>
      <Text style={[styles.text, { fontWeight: '700' }]}>{value}</Text>
    </View>
  );
}

function range(i: Interval, ongoing: string): string {
  return `${clock(i.start)} – ${i.open ? ongoing : clock(i.end)} · ${formatMinutes(intervalMinutes(i))}`;
}

function TimelineView({
  timeline: t,
  day,
  isToday,
  alertCount,
}: {
  timeline: Timeline;
  day: string;
  isToday: boolean;
  alertCount: number;
}) {
  const zoneNames = [...new Set(t.zones.map((z) => z.zone_name ?? 'Unknown zone'))];
  const zoneColor = (z: Span) =>
    ZONE_COLORS[zoneNames.indexOf((z as ZoneVisit).zone_name ?? 'Unknown zone') % ZONE_COLORS.length];
  const hasBreaks = t.breaks !== undefined || t.break_minutes !== undefined;

  const tracks: Track[] = [
    ...(t.shifts?.length ? [{ label: 'Shift', items: t.shifts, color: COLORS.shift }] : []),
    { label: 'On site', items: t.sessions, color: COLORS.onSite },
    ...(t.breaks ? [{ label: 'Breaks', items: t.breaks, color: COLORS.breaks }] : []),
    { label: 'Idle', items: t.idle, color: COLORS.idle },
    { label: 'Zones', items: t.zones, color: zoneColor },
  ];

  return (
    <View style={{ gap: 14 }}>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        <Stat label="On site" value={formatMinutes(t.on_site_minutes) ?? '0 min'} />
        {hasBreaks ? <Stat label="Breaks" value={formatMinutes(t.break_minutes ?? 0) ?? '0 min'} /> : null}
        <Stat label="Idle" value={formatMinutes(t.idle_minutes) ?? '0 min'} />
        <Stat label="First in" value={clock(t.first_check_in)} />
        <Stat label="Last out" value={isToday && t.sessions.some((s) => s.open) ? 'Still on site' : clock(t.last_check_out)} />
        <Stat label="Alerts" value={String(alertCount)} />
      </View>

      {!t.has_activity ? (
        <Card>
          <Text style={styles.muted}>
            No vest report or badge sighting for this worker on this day. Their presence is unknown; it is not recorded
            as absence.
          </Text>
        </Card>
      ) : (
        <>
          <Card style={{ gap: 10 }}>
            <DayTimeline day={day} tracks={tracks} />
          </Card>

          <View style={{ gap: 8 }}>
            <Text style={styles.label}>Zone history</Text>
            {t.zones.length === 0 ? <Text style={styles.faint}>Not placed in any zone on this day.</Text> : null}
            {t.zones.map((z, i) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <View style={{ width: 10, height: 10, borderRadius: 2, backgroundColor: zoneColor(z) }} />
                <Text style={[styles.text, { flex: 1 }]}>
                  {z.zone_name ?? 'Unknown zone'}
                  {z.simulated ? <Text style={styles.faint}> (simulated)</Text> : null}
                </Text>
                <Text style={styles.muted}>{range(z, 'now')}</Text>
              </View>
            ))}
            {zoneNames.length > 1 ? (
              <Text style={styles.faint}>
                Totals:{' '}
                {Object.entries(t.zone_minutes)
                  .map(([name, mins]) => `${name} ${formatMinutes(mins)}`)
                  .join(' · ')}
              </Text>
            ) : null}
          </View>

          <View style={{ gap: 6 }}>
            <Text style={styles.label}>Periods</Text>
            {(t.shifts ?? []).map((r, i) => (
              <Text key={`r${i}`} style={styles.muted}>
                Shift {r.shift_name}: {clock(r.start)} – {clock(r.end)}
              </Text>
            ))}
            {t.sessions.map((s, i) => (
              <Text key={`s${i}`} style={styles.text}>
                <Text style={{ color: COLORS.onSite }}>On site </Text>
                {range(s, 'still here')}
              </Text>
            ))}
            {(t.breaks ?? []).map((s, i) => (
              <Text key={`b${i}`} style={styles.text}>
                <Text style={{ color: COLORS.breaks }}>{describeBreak(s)} </Text>
                {range(s, 'ongoing')}
              </Text>
            ))}
            {t.idle.map((s, i) => (
              <Text key={`i${i}`} style={styles.text}>
                <Text style={{ color: COLORS.idle }}>Idle </Text>
                {range(s, 'ongoing')}
              </Text>
            ))}
          </View>
        </>
      )}

      <Text style={styles.faint}>
        Evidence: {t.evidence_sources.join(', ') || '—'} · times in {t.timezone}. A session ends automatically when the
        worker has not been seen for a while, at the time they were last seen.
      </Text>
    </View>
  );
}
