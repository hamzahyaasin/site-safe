import { useRouter } from 'expo-router';
import type { ReactNode } from 'react';
import { ActivityIndicator, Pressable, Switch, Text, View } from 'react-native';

import { C } from '@/constants/theme';
import { useSession } from '@/context/Session';
import { Button, Empty, styles } from './ui';

/** A selectable pill, as used for filters and pickers. */
export function Chip({
  label,
  selected,
  onPress,
  disabled,
  accessibilityLabel,
}: {
  label: string;
  selected: boolean;
  onPress: () => void;
  disabled?: boolean;
  accessibilityLabel?: string;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={accessibilityLabel ?? label}
      accessibilityState={{ selected, disabled }}
      onPress={onPress}
      disabled={disabled}
      style={({ pressed }) => [
        {
          paddingHorizontal: 12,
          paddingVertical: 6,
          borderRadius: 16,
          borderWidth: 1,
          borderColor: selected ? C.accent : C.border,
          backgroundColor: selected ? `${C.accent}22` : 'transparent',
        },
        (pressed || disabled) && { opacity: 0.6 },
      ]}>
      <Text style={{ color: selected ? C.accent : C.muted, fontWeight: '600', fontSize: 13 }}>{label}</Text>
    </Pressable>
  );
}

/** A labelled switch with optional help text. */
export function SwitchRow({
  label,
  help,
  value,
  onValueChange,
  disabled,
}: {
  label: string;
  help?: string;
  value: boolean;
  onValueChange: (value: boolean) => void;
  disabled?: boolean;
}) {
  return (
    <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
      <View style={{ flex: 1 }}>
        <Text style={[styles.text, disabled && { color: C.muted }]}>{label}</Text>
        {help ? <Text style={styles.faint}>{help}</Text> : null}
      </View>
      <Switch
        accessibilityLabel={label}
        value={value}
        disabled={disabled}
        onValueChange={onValueChange}
        trackColor={{ true: C.accent, false: C.border }}
      />
    </View>
  );
}

/** A field's validation message, shown under the input. */
export function FieldError({ children }: { children?: string }) {
  if (!children) return null;
  return <Text style={{ color: '#fca5a5', fontSize: 12 }}>{children}</Text>;
}

/**
 * Render ``children`` only for a signed-in user whose role passes ``allow``.
 * The API enforces the same rule; this keeps the app from offering screens
 * the server would refuse.
 */
export function RoleGate({ allow, children }: { allow: (role: string | null | undefined) => boolean; children: ReactNode }) {
  const { profile } = useSession();
  const router = useRouter();
  if (!profile) {
    return (
      <View style={[styles.screen, { alignItems: 'center', paddingTop: 40 }]}>
        <ActivityIndicator color={C.accent} />
      </View>
    );
  }
  if (!allow(profile.role)) {
    return (
      <View style={[styles.screen, { padding: 16, gap: 12 }]}>
        <Empty title="Not available for your role" detail={`Signed in as ${profile.role_label}.`} />
        <Button
          title="Back"
          tone="secondary"
          onPress={() => (router.canGoBack() ? router.back() : router.replace('/settings'))}
        />
      </View>
    );
  }
  return <>{children}</>;
}
