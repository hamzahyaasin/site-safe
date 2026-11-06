import { useRouter } from 'expo-router';
import { Pressable, ScrollView, Text } from 'react-native';

import { Screen, styles } from '@/components/ui';
import { C } from '@/constants/theme';
import { useSession } from '@/context/Session';
import { adminSections } from '@/lib/roles';

/** The administration menu: only the sections the signed-in role may use. */
export default function AdminHome() {
  const router = useRouter();
  const { profile } = useSession();
  const sections = adminSections(profile?.role);

  return (
    <Screen>
      <ScrollView contentContainerStyle={{ padding: 16, gap: 12 }}>
        <Text style={styles.muted}>
          Changes save to the server straight away and apply across the whole system: the dashboard, the cameras and
          every phone.
        </Text>
        {sections.map((s) => (
          <Pressable
            key={s.route}
            accessibilityRole="button"
            accessibilityLabel={s.title}
            onPress={() => router.push(s.href)}
            style={({ pressed }) => [styles.card, { gap: 4 }, pressed && { opacity: 0.7 }]}>
            <Text style={styles.title}>{s.title} →</Text>
            <Text style={styles.muted}>{s.detail}</Text>
          </Pressable>
        ))}
        {profile?.role === 'SAFETY_OFFICER' ? (
          <Text style={styles.faint}>Alert rules and shift schedules are changed by an Admin.</Text>
        ) : null}
        <Text style={[styles.faint, { color: C.faint }]}>
          Worker activity (zone history, time on site, breaks and violations) opens from a worker on the Workers tab.
        </Text>
      </ScrollView>
    </Screen>
  );
}
