import { api, asList } from './api';
import { ROLE_LABEL, ROLES } from './roles';
import type { Role } from './types';

/**
 * One alert rule from /api/v1/alert-config/. A rule with ``zone`` null is
 * the global rule for its alert type; a rule with a zone overrides it there.
 */
export interface AlertRule {
  id: number;
  zone: number | null;
  zone_name: string;
  alert_type: string;
  is_enabled: boolean;
  threshold_seconds: number;
  notify_email: boolean;
  notify_push: boolean;
  /** Roles notified of this alert type; an empty list means every role. */
  notify_roles?: Role[];
  updated_at: string;
}

export type RulePatch = Partial<
  Pick<AlertRule, 'is_enabled' | 'threshold_seconds' | 'notify_email' | 'notify_push' | 'notify_roles'>
>;

/** Display order: the always-on life-safety types first, then the rest (alerts.models.AlertType). */
export const ALERT_TYPE_ORDER = [
  'SOS',
  'FIRE',
  'GAS',
  'FALL',
  'SMOKE',
  'PPE_VIOLATION',
  'ZONE_BREACH',
  'DANGER_AREA',
  'VEHICLE_PROXIMITY',
  'INACTIVITY',
];

/** A panic button, a fire or a gas leak must always reach the command centre; the server refuses to disable them. */
export const ALWAYS_ENABLED = new Set(['SOS', 'FIRE', 'GAS']);

export function canDisable(alertType: string): boolean {
  return !ALWAYS_ENABLED.has(alertType);
}

/**
 * Alert types whose ``threshold_seconds`` changes behaviour. Only INACTIVITY
 * uses it: the cameras read it as the stationary timeout (0 keeps the
 * camera's own default). For other types the value is stored but unused, so
 * it is not offered for editing.
 */
export const THRESHOLDS: Record<string, { label: string; help: string }> = {
  INACTIVITY: {
    label: 'Inactivity timeout (seconds)',
    help: 'How long a worker may stay still before an Inactivity alert. 0 keeps each camera’s own default.',
  },
};

export function hasThreshold(alertType: string): boolean {
  return alertType in THRESHOLDS;
}

/** Parse a threshold typed by the user: a whole number of seconds, zero or more (as the server requires). */
export function parseThreshold(text: string): { value: number } | { error: string } {
  const t = text.trim();
  if (!/^\d+$/.test(t)) return { error: 'Enter a whole number of seconds (0 or more).' };
  const value = Number(t);
  if (!Number.isSafeInteger(value) || value > 2147483647) return { error: 'That number is too large.' };
  return { value };
}

export interface RuleGroup {
  alertType: string;
  global: AlertRule | null;
  overrides: AlertRule[];
}

function typeRank(t: string): number {
  const i = ALERT_TYPE_ORDER.indexOf(t);
  return i === -1 ? ALERT_TYPE_ORDER.length : i;
}

/** Group rules by alert type: the global rule first, then its zone overrides by zone name. */
export function groupRules(rules: AlertRule[]): RuleGroup[] {
  const groups = new Map<string, RuleGroup>();
  for (const rule of rules) {
    const g = groups.get(rule.alert_type) ?? { alertType: rule.alert_type, global: null, overrides: [] };
    if (rule.zone == null) g.global = rule;
    else g.overrides.push(rule);
    groups.set(rule.alert_type, g);
  }
  for (const g of groups.values()) g.overrides.sort((a, b) => a.zone_name.localeCompare(b.zone_name));
  return [...groups.values()].sort(
    (a, b) => typeRank(a.alertType) - typeRank(b.alertType) || a.alertType.localeCompare(b.alertType),
  );
}

/**
 * Toggle one role in a notify_roles list, where an empty list means every
 * role. Picking a role while "every role" is on narrows to that role;
 * removing the last picked role returns to every role, so a rule can never
 * end up notifying nobody by accident.
 */
export function toggleRole(current: Role[] | undefined, role: Role): Role[] {
  const list = current ?? [];
  const next = list.includes(role) ? list.filter((r) => r !== role) : [...list, role];
  return ROLES.filter((r) => next.includes(r));
}

/** "Every role" or "Admin, Safety Officer". */
export function describeRoles(roles: Role[] | undefined): string {
  if (!roles || roles.length === 0) return 'Every role';
  return ROLES.filter((r) => roles.includes(r))
    .map((r) => ROLE_LABEL[r])
    .join(', ');
}

export async function fetchAlertRules(): Promise<AlertRule[]> {
  return asList(await api.get<AlertRule[]>('v1/alert-config/'));
}

/** Save a change to one rule; the server applies it to the whole system at once. */
export function updateAlertRule(id: number, patch: RulePatch): Promise<AlertRule> {
  return api.patch<AlertRule>(`v1/alert-config/${id}/`, patch);
}
