import { Text, View } from 'react-native';

import { styles } from '@/components/ui';
import { C } from '@/constants/theme';
import { intervalSpan, type Interval } from '@/lib/activity';

export const ZONE_COLORS = ['#3b82f6', '#a855f7', '#14b8a6', '#f43f5e', '#84cc16', '#eab308'];

/** Anything with a start and end on the day; ``open`` ones are drawn fainter. */
export type Span = Pick<Interval, 'start' | 'end'> & { open?: boolean };

export interface Track {
  label: string;
  items: Span[];
  color: string | ((item: Span) => string);
}

/** Midnight-to-midnight bars, one per track, as on the dashboard's worker timeline. */
export function DayTimeline({ day, tracks }: { day: string; tracks: Track[] }) {
  return (
    <View style={{ gap: 6 }}>
      {tracks.map((track) => (
        <View key={track.label} style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          <Text style={[styles.faint, { width: 56, fontSize: 11 }]}>{track.label}</Text>
          <View
            accessibilityLabel={`${track.label}: ${track.items.length} period${track.items.length === 1 ? '' : 's'}`}
            style={{ flex: 1, height: 18, borderRadius: 4, backgroundColor: '#27272a99', overflow: 'hidden' }}>
            {track.items.map((item, i) => {
              const span = intervalSpan(day, item);
              if (!span) return null;
              const color = typeof track.color === 'function' ? track.color(item) : track.color;
              return (
                <View
                  key={i}
                  style={{
                    position: 'absolute',
                    top: 0,
                    bottom: 0,
                    left: `${span.left * 100}%`,
                    width: `${Math.max(0.4, span.width * 100)}%`,
                    backgroundColor: color,
                    opacity: item.open ? 0.6 : 0.9,
                  }}
                />
              );
            })}
          </View>
        </View>
      ))}
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginLeft: 64 }}>
        {['00', '06', '12', '18', '24'].map((h) => (
          <Text key={h} style={{ color: C.faint, fontSize: 10 }}>
            {h}:00
          </Text>
        ))}
      </View>
    </View>
  );
}
