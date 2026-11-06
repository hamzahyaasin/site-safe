import { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, RefreshControl, ScrollView, Text, View } from 'react-native';

import { Chip, FieldError, SwitchRow } from '@/components/forms';
import { Badge, Button, Card, Empty, ErrorText, Field, Screen, styles } from '@/components/ui';
import { C } from '@/constants/theme';
import {
  canDisable,
  describeRoles,
  fetchAlertRules,
  groupRules,
  hasThreshold,
  parseThreshold,
  THRESHOLDS,
  toggleRole,
  updateAlertRule,
  type AlertRule,
  type RulePatch,
} from '@/lib/alertRules';
import { fieldErrors } from '@/lib/api';
import { formatType } from '@/lib/format';
import { ROLE_LABEL, ROLES } from '@/lib/roles';

/**
 * Admin alert configuration (/api/v1/alert-config/): per alert type, switch
 * it on or off, set the inactivity timeout, and choose push / e-mail and the
 * roles notified. Each change is saved to the server as it is made.
 */
export default function AlertRules() {
  const [rules, setRules] = useState<AlertRule[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    try {
      setRules(await fetchAlertRules());
      setError('');
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const t = setTimeout(load, 0);
    return () => clearTimeout(t);
  }, [load]);

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }, [load]);

  const onSaved = useCallback((rule: AlertRule) => {
    setRules((list) => list.map((r) => (r.id === rule.id ? rule : r)));
  }, []);

  const groups = groupRules(rules);

  return (
    <Screen>
      <ScrollView
        contentContainerStyle={{ padding: 12, gap: 12 }}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} tintColor={C.accent} />}>
        <Text style={styles.muted}>
          Each change is saved immediately and applies across the system. Cameras pick up new rules within 15
          seconds. SOS, fire and gas alerts are always on.
        </Text>
        {error ? <ErrorText>{error}</ErrorText> : null}
        {loading ? <ActivityIndicator color={C.accent} style={{ marginTop: 24 }} /> : null}
        {!loading && !error && groups.length === 0 ? <Empty title="No alert rules on the server" /> : null}
        {groups.map((g) => (
          <View key={g.alertType} style={{ gap: 8 }}>
            {g.global ? <RuleCard rule={g.global} onSaved={onSaved} /> : null}
            {g.overrides.length ? <Overrides alertType={g.alertType} rules={g.overrides} onSaved={onSaved} /> : null}
          </View>
        ))}
      </ScrollView>
    </Screen>
  );
}

function Overrides({ alertType, rules, onSaved }: { alertType: string; rules: AlertRule[]; onSaved: (r: AlertRule) => void }) {
  const [open, setOpen] = useState(false);
  return (
    <View style={{ gap: 8, paddingLeft: 12, borderLeftWidth: 2, borderLeftColor: C.border }}>
      <Pressable
        accessibilityRole="button"
        accessibilityState={{ expanded: open }}
        onPress={() => setOpen((v) => !v)}
        style={({ pressed }) => [pressed && { opacity: 0.6 }]}>
        <Text style={{ color: C.accent, fontSize: 13 }}>
          {open ? '▾' : '▸'} {rules.length} zone override{rules.length === 1 ? '' : 's'} for {formatType(alertType)}
        </Text>
      </Pressable>
      {open ? rules.map((r) => <RuleCard key={r.id} rule={r} onSaved={onSaved} />) : null}
    </View>
  );
}

function RuleCard({ rule, onSaved }: { rule: AlertRule; onSaved: (r: AlertRule) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [threshold, setThreshold] = useState(String(rule.threshold_seconds));
  const [thresholdError, setThresholdError] = useState('');
  const locked = !canDisable(rule.alert_type);
  const thresholdInfo = THRESHOLDS[rule.alert_type];

  async function save(patch: RulePatch) {
    setBusy(true);
    setError('');
    try {
      const saved = await updateAlertRule(rule.id, patch);
      onSaved(saved);
      if ('threshold_seconds' in patch) setThreshold(String(saved.threshold_seconds));
    } catch (e) {
      const errs = fieldErrors(e);
      if (errs.threshold_seconds) setThresholdError(errs.threshold_seconds);
      setError(
        Object.entries(errs)
          .filter(([k]) => k !== 'threshold_seconds')
          // Server messages for the switch are full sentences; name any other field.
          .map(([k, v]) => (k === 'form' || k === 'is_enabled' ? v : `${k}: ${v}`))
          .join(' '),
      );
    } finally {
      setBusy(false);
    }
  }

  function saveThreshold() {
    const parsed = parseThreshold(threshold);
    if ('error' in parsed) {
      setThresholdError(parsed.error);
      return;
    }
    setThresholdError('');
    void save({ threshold_seconds: parsed.value });
  }

  const roles = rule.notify_roles;
  const thresholdChanged = threshold.trim() !== String(rule.threshold_seconds);

  return (
    <Card style={{ gap: 12, opacity: busy ? 0.7 : 1 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
        <View style={{ flex: 1 }}>
          <Text style={styles.title}>{formatType(rule.alert_type)}</Text>
          <Text style={styles.faint}>{rule.zone == null ? 'All zones' : `Zone override · ${rule.zone_name}`}</Text>
        </View>
        {locked ? (
          <Badge label="Always on" color={C.good} />
        ) : (
          <Badge label={rule.is_enabled ? 'On' : 'Off'} color={rule.is_enabled ? C.good : C.faint} />
        )}
      </View>

      <SwitchRow
        label="Raise this alert"
        help={locked ? 'Life-safety alert: cannot be switched off.' : undefined}
        value={rule.is_enabled || locked}
        disabled={busy || locked}
        onValueChange={(v) => void save({ is_enabled: v })}
      />

      {hasThreshold(rule.alert_type) ? (
        <View style={{ gap: 6 }}>
          <Field
            label={thresholdInfo.label}
            value={threshold}
            onChangeText={(t) => {
              setThreshold(t);
              setThresholdError('');
            }}
            keyboardType="number-pad"
            editable={!busy}
            onSubmitEditing={saveThreshold}
          />
          <Text style={styles.faint}>{thresholdInfo.help}</Text>
          <FieldError>{thresholdError}</FieldError>
          {thresholdChanged ? <Button title="Save timeout" onPress={saveThreshold} busy={busy} /> : null}
        </View>
      ) : null}

      <SwitchRow
        label="Push notification"
        value={rule.notify_push}
        disabled={busy}
        onValueChange={(v) => void save({ notify_push: v })}
      />
      <SwitchRow
        label="E-mail"
        value={rule.notify_email}
        disabled={busy}
        onValueChange={(v) => void save({ notify_email: v })}
      />

      {roles !== undefined ? (
        <View style={{ gap: 6 }}>
          <Text style={styles.label}>Notify</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            <Chip
              label="Every role"
              selected={roles.length === 0}
              disabled={busy}
              onPress={() => roles.length && void save({ notify_roles: [] })}
            />
            {ROLES.map((role) => (
              <Chip
                key={role}
                label={ROLE_LABEL[role]}
                selected={roles.includes(role)}
                disabled={busy}
                onPress={() => void save({ notify_roles: toggleRole(roles, role) })}
              />
            ))}
          </View>
          <Text style={styles.faint}>
            Push and e-mail for this alert go to: {describeRoles(roles)}. Each person&apos;s own notification settings
            still apply.
          </Text>
        </View>
      ) : (
        <Text style={styles.faint}>This server does not support choosing which roles are notified.</Text>
      )}

      {error ? <ErrorText>{error}</ErrorText> : null}
    </Card>
  );
}
