import { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, RefreshControl, ScrollView, Text, View } from 'react-native';

import { Chip, FieldError } from '@/components/forms';
import { Badge, Button, Card, Empty, ErrorText, Field, Screen, styles } from '@/components/ui';
import { C } from '@/constants/theme';
import { fieldErrors } from '@/lib/api';
import { formatDateTime } from '@/lib/format';
import {
  dayOptions,
  fetchCurrentPermits,
  fetchPermitZones,
  issuePermit,
  MAX_PERMIT_HOURS,
  newDraft,
  permitStatus,
  revokePermit,
  validatePermit,
  withDuration,
  type HotWorkPermit,
  type PermitDraft,
} from '@/lib/permits';
import type { Zone } from '@/lib/types';

const STATUS = {
  active: { label: 'Active now', color: C.accent },
  upcoming: { label: 'Upcoming', color: '#3b82f6' },
  expired: { label: 'Expired', color: C.faint },
  revoked: { label: 'Revoked', color: C.faint },
} as const;

const DURATIONS = [1, 2, 4, 8, MAX_PERMIT_HOURS];
const FORM_FIELDS = ['zone', 'description', 'starts_at', 'ends_at'];

/** Server errors that have no input of their own, as one message. */
function otherErrors(errors: Record<string, string>): string {
  return Object.entries(errors)
    .filter(([k]) => !FORM_FIELDS.includes(k))
    .map(([k, v]) => (k === 'form' ? v : `${k}: ${v}`))
    .join(' ');
}

/**
 * Hot-work permits (/api/v1/hot-work-permits/). Fire or smoke seen in a
 * zone during its permit is still recorded, at reduced severity; a permit
 * never hides fire. Safety Officers and Admins issue and revoke.
 */
export default function Permits() {
  const [permits, setPermits] = useState<HotWorkPermit[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const [issuing, setIssuing] = useState(false);
  const [now, setNow] = useState(() => Date.now());

  const load = useCallback(async () => {
    try {
      setPermits(await fetchCurrentPermits());
      setError('');
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setNow(Date.now());
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const first = setTimeout(load, 0);
    // Permits start and expire on their own; refresh so their status stays true.
    const timer = setInterval(load, 60000);
    return () => {
      clearTimeout(first);
      clearInterval(timer);
    };
  }, [load]);

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }, [load]);

  return (
    <Screen>
      <ScrollView
        contentContainerStyle={{ padding: 12, gap: 12 }}
        keyboardShouldPersistTaps="handled"
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={C.accent} />}>
        <Text style={styles.muted}>
          During a permit, fire and smoke seen in its zone are still recorded and shown, at reduced severity and linked
          to the permit. A permit never switches fire alerts off.
        </Text>
        {issuing ? (
          <IssueForm
            onCancel={() => setIssuing(false)}
            onIssued={() => {
              setIssuing(false);
              void load();
            }}
          />
        ) : (
          <Button title="Issue a permit" onPress={() => setIssuing(true)} />
        )}
        {error ? <ErrorText>{error}</ErrorText> : null}
        <Text style={[styles.label, { marginTop: 4 }]}>Active and upcoming</Text>
        {loading ? <ActivityIndicator color={C.accent} /> : null}
        {!loading && !error && permits.length === 0 ? (
          <Empty title="No active or upcoming permits" detail="Issued permits appear here until they end." />
        ) : null}
        {permits.map((p) => (
          <PermitCard key={p.id} permit={p} now={now} onChanged={load} />
        ))}
      </ScrollView>
    </Screen>
  );
}

function PermitCard({ permit, now, onChanged }: { permit: HotWorkPermit; now: number; onChanged: () => void }) {
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const status = STATUS[permitStatus(permit, now)];

  async function revoke() {
    setBusy(true);
    setError('');
    try {
      await revokePermit(permit.id);
      setConfirming(false);
      onChanged();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card style={{ gap: 6, borderLeftWidth: 4, borderLeftColor: status.color }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
        <Text style={[styles.title, { flex: 1 }]}>{permit.zone_name}</Text>
        <Badge label={status.label} color={status.color} />
      </View>
      <Text style={styles.text}>{permit.description}</Text>
      <Text style={styles.muted}>
        {formatDateTime(permit.starts_at)} – {formatDateTime(permit.ends_at)}
      </Text>
      <Text style={styles.faint}>Issued by {permit.issued_by_email ?? 'unknown'}</Text>
      {error ? <ErrorText>{error}</ErrorText> : null}
      {confirming ? (
        <View style={{ gap: 8, marginTop: 4 }}>
          <Text style={styles.text}>Revoke this permit? Fire and smoke in {permit.zone_name} go back to full severity.</Text>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1 }}>
              <Button title="Cancel" tone="secondary" onPress={() => setConfirming(false)} disabled={busy} />
            </View>
            <View style={{ flex: 1 }}>
              <Button title="Revoke" tone="danger" onPress={revoke} busy={busy} />
            </View>
          </View>
        </View>
      ) : (
        <Button title="Revoke permit" tone="secondary" onPress={() => setConfirming(true)} />
      )}
    </Card>
  );
}

function IssueForm({ onCancel, onIssued }: { onCancel: () => void; onIssued: () => void }) {
  const [draft, setDraft] = useState<PermitDraft>(() => newDraft());
  const [zones, setZones] = useState<Zone[] | null>(null);
  const [zoneError, setZoneError] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const days = dayOptions();

  useEffect(() => {
    fetchPermitZones().then(setZones, (e) => setZoneError((e as Error).message));
  }, []);

  const update = (patch: Partial<PermitDraft>) => {
    setDraft((d) => ({ ...d, ...patch }));
    setErrors({});
  };

  async function submit() {
    const { errors: local, body } = validatePermit(draft);
    if (!body) {
      setErrors(local);
      return;
    }
    setBusy(true);
    setErrors({});
    try {
      await issuePermit(body);
      onIssued();
    } catch (e) {
      setErrors(fieldErrors(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card style={{ gap: 12 }}>
      <Text style={styles.title}>Issue a hot-work permit</Text>

      <View style={{ gap: 6 }}>
        <Text style={styles.label}>Zone</Text>
        {zoneError ? <ErrorText>{zoneError}</ErrorText> : null}
        {zones === null && !zoneError ? <ActivityIndicator color={C.accent} /> : null}
        {zones && zones.length === 0 ? <Text style={styles.faint}>No active zones. An Admin adds zones on the dashboard.</Text> : null}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {zones?.map((z) => (
            <Chip key={z.id} label={z.name} selected={draft.zone === z.id} onPress={() => update({ zone: z.id })} />
          ))}
        </View>
        <FieldError>{errors.zone}</FieldError>
      </View>

      <View style={{ gap: 6 }}>
        <Field
          label="Description"
          value={draft.description}
          onChangeText={(description) => update({ description })}
          placeholder="Welding level 3 beams"
          maxLength={200}
        />
        <FieldError>{errors.description}</FieldError>
      </View>

      <DayTime
        label="Starts"
        days={days}
        day={draft.startDay}
        time={draft.startTime}
        onChange={(startDay, startTime) => update({ startDay, startTime })}
        error={errors.starts_at}
      />
      <DayTime
        label="Ends"
        days={days}
        day={draft.endDay}
        time={draft.endTime}
        onChange={(endDay, endTime) => update({ endDay, endTime })}
        error={errors.ends_at}
      />
      <View style={{ gap: 6 }}>
        <Text style={styles.faint}>Or set the length from the start (at most {MAX_PERMIT_HOURS} hours):</Text>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {DURATIONS.map((h) => (
            <Chip
              key={h}
              label={`${h} h`}
              selected={false}
              onPress={() => {
                setDraft((d) => withDuration(d, h));
                setErrors({});
              }}
            />
          ))}
        </View>
      </View>

      {otherErrors(errors) ? <ErrorText>{otherErrors(errors)}</ErrorText> : null}
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1 }}>
          <Button title="Cancel" tone="secondary" onPress={onCancel} disabled={busy} />
        </View>
        <View style={{ flex: 1 }}>
          <Button title="Issue permit" onPress={submit} busy={busy} />
        </View>
      </View>
    </Card>
  );
}

function DayTime({
  label,
  days,
  day,
  time,
  onChange,
  error,
}: {
  label: string;
  days: { value: string; label: string }[];
  day: string;
  time: string;
  onChange: (day: string, time: string) => void;
  error?: string;
}) {
  return (
    <View style={{ gap: 6 }}>
      <Text style={styles.label}>{label}</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
        {days.map((d) => (
          <Chip
            key={d.value}
            label={d.label}
            accessibilityLabel={`${label} ${d.label}`}
            selected={day === d.value}
            onPress={() => onChange(d.value, time)}
          />
        ))}
      </ScrollView>
      <Field
        label={`${label} at (HH:MM, 24-hour)`}
        value={time}
        onChangeText={(t) => onChange(day, t)}
        placeholder="14:30"
        keyboardType="numbers-and-punctuation"
        maxLength={5}
      />
      <FieldError>{error}</FieldError>
    </View>
  );
}
