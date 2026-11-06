import { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, RefreshControl, ScrollView, Text, View } from 'react-native';

import { Chip, FieldError } from '@/components/forms';
import { Badge, Button, Card, Empty, ErrorText, Field, Screen, styles } from '@/components/ui';
import { C } from '@/constants/theme';
import { useSession } from '@/context/Session';
import { fieldErrors } from '@/lib/api';
import { isAdmin } from '@/lib/roles';
import {
  createShift,
  DAY_NAMES,
  daysLabel,
  draftFrom,
  endsNextDay,
  fetchShifts,
  fetchShiftZones,
  MAX_BREAK_MINUTES,
  newDraft,
  parseTime,
  setShiftActive,
  timesLabel,
  updateShift,
  validateShift,
  type Shift,
  type ShiftDraft,
} from '@/lib/shifts';
import type { Zone } from '@/lib/types';

const FORM_FIELDS = ['name', 'days_of_week', 'start_time', 'end_time', 'zone', 'break_threshold_minutes'];

/** Server errors that have no input of their own, as one message. */
function otherErrors(errors: Record<string, string>): string {
  return Object.entries(errors)
    .filter(([k]) => !FORM_FIELDS.includes(k))
    .map(([k, v]) => (k === 'form' ? v : `${k}: ${v}`))
    .join(' ');
}

/**
 * Shift schedules (/api/v1/shifts/). While any shift is active, routine
 * camera alerts (PPE, vehicle proximity, inactivity) are recorded only
 * inside a shift for their zone or the whole site; SOS, fire, smoke, gas,
 * falls, zone breaches and danger areas are always recorded. Admins create,
 * edit, deactivate and reactivate shifts; deactivating keeps the shift.
 */
export default function Shifts() {
  const { profile } = useSession();
  const canEdit = isAdmin(profile?.role);
  const [shifts, setShifts] = useState<Shift[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  // null: no form open; 'new': adding; a shift: editing it.
  const [editing, setEditing] = useState<Shift | 'new' | null>(null);

  const load = useCallback(async () => {
    try {
      setShifts(await fetchShifts());
      setError('');
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const first = setTimeout(load, 0);
    // Shifts start and end on their own; refresh so "Running now" stays true.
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

  const timezone = shifts[0]?.timezone;
  const anyActive = shifts.some((s) => s.is_active);
  const saved = () => {
    setEditing(null);
    void load();
  };

  return (
    <Screen>
      <ScrollView
        contentContainerStyle={{ padding: 12, gap: 12 }}
        keyboardShouldPersistTaps="handled"
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={C.accent} />}>
        <Text style={styles.muted}>
          While any shift is active, PPE, vehicle-proximity and inactivity alerts are recorded only during a shift for
          their zone or the whole site. SOS, fire, smoke, gas, falls, zone breaches and danger areas are always recorded.
          {!loading && !error && !anyActive ? ' No shift is active, so every alert is recorded at all times.' : ''}
        </Text>
        <Text style={styles.faint}>
          Times are site time{timezone ? ` (${timezone})` : ''}. Idle time, or time away from site between sessions in
          a shift, longer than the shift&apos;s break threshold counts as a break.
        </Text>
        {canEdit && editing === 'new' ? <ShiftForm onCancel={() => setEditing(null)} onSaved={saved} /> : null}
        {canEdit && editing === null ? <Button title="Add a shift" onPress={() => setEditing('new')} /> : null}
        {error ? <ErrorText>{error}</ErrorText> : null}
        {loading ? <ActivityIndicator color={C.accent} /> : null}
        {!loading && !error && shifts.length === 0 ? (
          <Empty title="No shifts" detail="Without shifts, monitoring runs at all times." />
        ) : null}
        {shifts.map((s) =>
          canEdit && editing !== 'new' && editing?.id === s.id ? (
            <ShiftForm key={s.id} shift={s} onCancel={() => setEditing(null)} onSaved={saved} />
          ) : (
            <ShiftCard key={s.id} shift={s} canEdit={canEdit && editing === null} onEdit={() => setEditing(s)} onChanged={load} />
          ),
        )}
      </ScrollView>
    </Screen>
  );
}

function ShiftCard({
  shift,
  canEdit,
  onEdit,
  onChanged,
}: {
  shift: Shift;
  canEdit: boolean;
  onEdit: () => void;
  onChanged: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const state = !shift.is_active
    ? { label: 'Inactive', color: C.faint }
    : shift.is_running
      ? { label: 'Running now', color: C.good }
      : { label: 'Active', color: C.accent };

  async function toggle() {
    setBusy(true);
    setError('');
    try {
      await setShiftActive(shift.id, !shift.is_active);
      onChanged();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Card style={{ gap: 6, borderLeftWidth: 4, borderLeftColor: state.color, opacity: shift.is_active ? 1 : 0.75 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
        <Text style={[styles.title, { flex: 1 }]}>{shift.name}</Text>
        <Badge label={state.label} color={state.color} />
      </View>
      <Text style={styles.text}>
        {daysLabel(shift.days_of_week)} · {timesLabel(shift)}
      </Text>
      <Text style={styles.muted}>
        {shift.zone_name ?? 'Whole site'} · break after {shift.break_threshold_minutes} min
      </Text>
      {error ? <ErrorText>{error}</ErrorText> : null}
      {canEdit ? (
        <View style={{ flexDirection: 'row', gap: 8, marginTop: 4 }}>
          <View style={{ flex: 1 }}>
            <Button title="Edit" tone="secondary" onPress={onEdit} disabled={busy} />
          </View>
          <View style={{ flex: 1 }}>
            <Button title={shift.is_active ? 'Deactivate' : 'Reactivate'} tone="secondary" onPress={toggle} busy={busy} />
          </View>
        </View>
      ) : null}
    </Card>
  );
}

function ShiftForm({ shift, onCancel, onSaved }: { shift?: Shift; onCancel: () => void; onSaved: () => void }) {
  const [draft, setDraft] = useState<ShiftDraft>(() => (shift ? draftFrom(shift) : newDraft()));
  const [zones, setZones] = useState<Zone[] | null>(null);
  const [zoneError, setZoneError] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    fetchShiftZones().then(setZones, (e) => setZoneError((e as Error).message));
  }, []);

  const update = (patch: Partial<ShiftDraft>) => {
    setDraft((d) => ({ ...d, ...patch }));
    setErrors({});
  };
  const toggleDay = (day: number) =>
    update({ days: draft.days.includes(day) ? draft.days.filter((d) => d !== day) : [...draft.days, day] });

  async function submit() {
    const { errors: local, body } = validateShift(draft);
    if (!body) {
      setErrors(local);
      return;
    }
    setBusy(true);
    setErrors({});
    try {
      if (shift) await updateShift(shift.id, body);
      else await createShift(body);
      onSaved();
    } catch (e) {
      setErrors(fieldErrors(e));
    } finally {
      setBusy(false);
    }
  }

  const start = parseTime(draft.startTime);
  const end = parseTime(draft.endTime);
  // A zone the shift keeps but that is no longer active stays selectable.
  const zoneChoices =
    shift?.zone != null && zones && !zones.some((z) => z.id === shift.zone)
      ? [...zones, { id: shift.zone, name: shift.zone_name ?? `Zone ${shift.zone}` }]
      : (zones ?? []);

  return (
    <Card style={{ gap: 12 }}>
      <Text style={styles.title}>{shift ? `Edit ${shift.name}` : 'Add a shift'}</Text>

      <View style={{ gap: 6 }}>
        <Field label="Name" value={draft.name} onChangeText={(name) => update({ name })} placeholder="Day shift" maxLength={60} />
        <FieldError>{errors.name}</FieldError>
      </View>

      <View style={{ gap: 6 }}>
        <Text style={styles.label}>Starts on</Text>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          {DAY_NAMES.map((name, day) => (
            <Chip key={name} label={name} selected={draft.days.includes(day)} onPress={() => toggleDay(day)} />
          ))}
        </View>
        <FieldError>{errors.days_of_week}</FieldError>
      </View>

      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1, gap: 6 }}>
          <Field
            label="Start (HH:MM)"
            value={draft.startTime}
            onChangeText={(startTime) => update({ startTime })}
            placeholder="08:00"
            keyboardType="numbers-and-punctuation"
            maxLength={5}
          />
          <FieldError>{errors.start_time}</FieldError>
        </View>
        <View style={{ flex: 1, gap: 6 }}>
          <Field
            label="End (HH:MM)"
            value={draft.endTime}
            onChangeText={(endTime) => update({ endTime })}
            placeholder="17:00"
            keyboardType="numbers-and-punctuation"
            maxLength={5}
          />
          <FieldError>{errors.end_time}</FieldError>
        </View>
      </View>
      {start && end && endsNextDay(start, end) ? (
        <Text style={styles.faint}>
          {start === end ? 'Runs for 24 hours from the start.' : `Ends at ${end} the next day.`}
        </Text>
      ) : null}

      <View style={{ gap: 6 }}>
        <Text style={styles.label}>Zone</Text>
        {zoneError ? <ErrorText>{zoneError}</ErrorText> : null}
        {zones === null && !zoneError ? <ActivityIndicator color={C.accent} /> : null}
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
          <Chip label="Whole site" selected={draft.zone === null} onPress={() => update({ zone: null })} />
          {zoneChoices.map((z) => (
            <Chip key={z.id} label={z.name} selected={draft.zone === z.id} onPress={() => update({ zone: z.id })} />
          ))}
        </View>
        <FieldError>{errors.zone}</FieldError>
      </View>

      <View style={{ gap: 6 }}>
        <Field
          label={`Break threshold (minutes, 1–${MAX_BREAK_MINUTES})`}
          value={draft.breakMinutes}
          onChangeText={(breakMinutes) => update({ breakMinutes })}
          placeholder="15"
          keyboardType="number-pad"
          maxLength={3}
        />
        <FieldError>{errors.break_threshold_minutes}</FieldError>
      </View>

      {otherErrors(errors) ? <ErrorText>{otherErrors(errors)}</ErrorText> : null}
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1 }}>
          <Button title="Cancel" tone="secondary" onPress={onCancel} disabled={busy} />
        </View>
        <View style={{ flex: 1 }}>
          <Button title={shift ? 'Save' : 'Add shift'} onPress={submit} busy={busy} />
        </View>
      </View>
    </Card>
  );
}
