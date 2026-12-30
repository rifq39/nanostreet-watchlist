import { Pressable, Text, View } from 'react-native';
import type { WatchlistSort } from '../../business/models';

const OPTIONS = [
  { mode: 'saved', label: 'My order' },
  { mode: 'daily_change', label: 'Top gainers' },
] as const;

export function SortToggle({ value, onChange }: { value: WatchlistSort; onChange: (mode: WatchlistSort) => void }) {
  return (
    <View className="flex-1 flex-row rounded-xl bg-slate-200 p-1">
      {OPTIONS.map(({ mode, label }) => {
        const selected = mode === value;
        return (
          <Pressable
            key={mode}
            accessibilityRole="button"
            accessibilityLabel={label}
            accessibilityState={{ selected }}
            aria-selected={selected}
            onPress={() => onChange(mode)}
            className={`h-9 flex-1 flex-row items-center justify-center gap-1.5 rounded-lg ${selected ? 'bg-white' : ''}`}
          >
            <Text className={`text-sm font-semibold ${selected ? 'text-slate-900' : 'text-slate-500'}`}>{label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}
