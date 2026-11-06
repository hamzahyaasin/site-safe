import { Stack, useSegments } from 'expo-router';

import { RoleGate } from '@/components/forms';
import { C } from '@/constants/theme';
import { adminRouteAllowed } from '@/lib/roles';

/**
 * The administration area, opened from Settings. Every screen in it is
 * checked against the signed-in role here (lib/roles.ts mirrors the API's
 * permissions), so a Viewer, or a Safety Officer on an Admin-only screen,
 * never sees controls the server would refuse.
 */
export default function AdminLayout() {
  const segments = useSegments() as string[];
  const route = segments[segments.indexOf('admin') + 1] ?? 'index';
  return (
    <RoleGate allow={(role) => adminRouteAllowed(role, route)}>
      <Stack screenOptions={{ headerStyle: { backgroundColor: C.card }, headerTintColor: C.text }}>
        <Stack.Screen name="index" options={{ title: 'Administration' }} />
        <Stack.Screen name="alert-rules" options={{ title: 'Alert rules' }} />
        <Stack.Screen name="permits" options={{ title: 'Hot-work permits' }} />
        <Stack.Screen name="shifts" options={{ title: 'Shift schedules' }} />
      </Stack>
    </RoleGate>
  );
}
