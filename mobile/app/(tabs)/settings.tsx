import { useRouter } from 'expo-router';
import { useState } from 'react';
import { Platform, Pressable, ScrollView, Switch, Text, View } from 'react-native';

import { Button, Card, ErrorText, Screen, styles } from '@/components/ui';
import { C } from '@/constants/theme';
import { useLiveAlerts } from '@/context/LiveAlerts';
import { useSession } from '@/context/Session';
import { api } from '@/lib/api';
import { adminSections } from '@/lib/roles';
import type { Profile } from '@/lib/types';

export default function Settings() {
  const { profile, email, server, push, notificationsAllowed, signOut, refreshProfile } = useSession();
  const { bannersEnabled, setBannersEnabled } = useLiveAlerts();
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const router = useRouter();
  // Admins and Safety Officers get the sections their role may use; Viewers none.
  const sections = adminSections(profile?.role);

  async function setPushPreference(value: boolean) {
    setSaving(true);
    setError('');
    try {
      await api.patch<Profile>('v1/profile/', { notify_push: value });
      await refreshProfile();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <Screen>
      <ScrollView contentContainerStyle={{ padding: 16, gap: 14 }}>
        <Card style={{ gap: 4 }}>
          <Text style={styles.title}>{profile?.full_name || email}</Text>
          <Text style={styles.muted}>{profile?.role_label ?? '…'}</Text>
          <Text style={styles.faint}>{server}</Text>
        </Card>

        <Card style={{ gap: 10 }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <View style={{ flex: 1, paddingRight: 12 }}>
              <Text style={styles.text}>Alerts while the app is open</Text>
              <Text style={styles.faint}>
                A banner with sound and vibration for every new alert, on any screen. Critical alerts vibrate longer.
                This phone only.
              </Text>
            </View>
            <Switch
              accessibilityLabel="Alerts while the app is open"
              value={bannersEnabled}
              onValueChange={(value) => void setBannersEnabled(value)}
              trackColor={{ true: C.accent, false: C.border }}
            />
          </View>
          {notificationsAllowed === false ? (
            <Text style={[styles.faint, { color: C.bad }]}>
              Notifications are blocked for Site-Safe. Allow them in the phone&apos;s settings to get banners and sound;
              the Alerts list still updates live.
            </Text>
          ) : null}
          {Platform.OS === 'web' ? (
            <Text style={styles.faint}>Banners need the app on a phone. Here the Alerts list and its count update live.</Text>
          ) : null}
        </Card>

        <Card style={{ gap: 10 }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <View style={{ flex: 1, paddingRight: 12 }}>
              <Text style={styles.text}>Push alerts</Text>
              <Text style={styles.faint}>Your account setting; it applies to every device you sign in on.</Text>
            </View>
            <Switch
              accessibilityLabel="Push alerts"
              value={profile?.notify_push ?? false}
              disabled={!profile || saving}
              onValueChange={setPushPreference}
              trackColor={{ true: C.accent, false: C.border }}
            />
          </View>
          <Text style={[styles.faint, { color: push?.ok ? C.good : C.faint }]}>
            {push === null
              ? 'Checking this device…'
              : push.ok
                ? 'This device is registered to receive alerts.'
                : push.reason}
          </Text>
          {push && !push.ok ? (
            <Text style={styles.faint}>While the app is open, alerts still arrive live, with the banner above.</Text>
          ) : null}
        </Card>

        {sections.length ? (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Administration"
            onPress={() => router.push('/admin')}
            style={({ pressed }) => [styles.card, { gap: 4 }, pressed && { opacity: 0.7 }]}>
            <Text style={styles.text}>Administration →</Text>
            <Text style={styles.faint}>{sections.map((s) => s.title).join(' · ')}</Text>
          </Pressable>
        ) : null}

        {error ? <ErrorText>{error}</ErrorText> : null}
        <Button title="Sign out" tone="secondary" onPress={signOut} />
      </ScrollView>
    </Screen>
  );
}
