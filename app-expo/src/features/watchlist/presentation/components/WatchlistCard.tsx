import { router } from 'expo-router';
import { Trash2 } from 'lucide-react-native';
import { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import type { WatchlistSummary } from '../../business/models';
import { countLabel } from '../format';
import { Button } from './Button';
import { Tag } from './Tag';

const PREVIEW_COUNT = 3;
const AVATAR_COLORS = ['bg-teal-600', 'bg-indigo-600', 'bg-rose-600', 'bg-orange-600', 'bg-violet-600'];

export function WatchlistCard({ watchlist, onDelete }: { watchlist: WatchlistSummary; onDelete: () => Promise<void> }) {
  const [confirming, setConfirming] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const { id, name, items } = watchlist;
  const hidden = items.length - PREVIEW_COUNT;

  async function confirm() {
    setDeleting(true);
    await onDelete();
    setDeleting(false);
    setConfirming(false);
  }

  return (
    <View className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
      <View className="flex-row items-center pr-2">
        <Pressable
          accessibilityRole="link"
          accessibilityLabel={`Open ${name}`}
          onPress={() => router.push({ pathname: '/watchlists/[id]', params: { id: String(id) } })}
          className="flex-1 flex-row items-center gap-4 p-4 hover:bg-slate-50 active:bg-slate-100"
        >
          <View className={`h-12 w-12 items-center justify-center rounded-2xl ${AVATAR_COLORS[id % AVATAR_COLORS.length]}`}>
            <Text className="text-xl font-bold text-white">{Array.from(name)[0]?.toUpperCase()}</Text>
          </View>
          <View className="flex-1 gap-1.5">
            <Text className="text-lg font-semibold text-slate-900" numberOfLines={1}>
              {name}
            </Text>
            {items.length > 0 ? (
              <View className="flex-row flex-wrap gap-1.5">
                {items.slice(0, PREVIEW_COUNT).map((item) => (
                  <Tag key={item.asset_id} label={item.symbol} type={item.type} />
                ))}
                {hidden > 0 && <Tag label={`+${hidden}`} />}
              </View>
            ) : (
              <Text className="text-sm text-slate-500">No assets yet</Text>
            )}
          </View>
        </Pressable>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={`Delete ${name}`}
          onPress={() => setConfirming(true)}
          className="h-11 w-11 items-center justify-center rounded-full hover:bg-red-50 active:bg-red-50"
        >
          <Trash2 size={18} color="#94a3b8" />
        </Pressable>
      </View>

      {confirming && (
        <View className="gap-3 border-t border-red-100 bg-red-50 p-4">
          <Text className="text-sm text-red-900">
            Delete "{name}"{items.length > 0 ? ` and its ${countLabel(items.length, 'asset')}` : ''}?
          </Text>
          <View className="flex-row gap-2">
            <Button label="Cancel" variant="plain" className="flex-1" onPress={() => setConfirming(false)} disabled={deleting} />
            <Button
              label={deleting ? 'Deleting…' : 'Delete'}
              variant="danger"
              className="flex-1"
              onPress={confirm}
              disabled={deleting}
            />
          </View>
        </View>
      )}
    </View>
  );
}
