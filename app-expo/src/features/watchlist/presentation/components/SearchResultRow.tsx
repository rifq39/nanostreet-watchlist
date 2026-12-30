import { Check, Plus } from 'lucide-react-native';
import { ActivityIndicator, Text, View } from 'react-native';
import type { Asset } from '../../business/models';
import { AssetAvatar } from './AssetAvatar';
import { IconButton } from './IconButton';
import { Tag } from './Tag';
import { ACCENT, ASSET_STYLES } from './theme';

type SearchResultRowProps = { asset: Asset; added: boolean; adding: boolean; disabled: boolean; onAdd: () => void };

export function SearchResultRow({ asset, added, adding, disabled, onAdd }: SearchResultRowProps) {
  const typeLabel = ASSET_STYLES[asset.type].label;
  // Coins without a rank show their id, so look-alikes can be told apart.
  const detail = asset.exchange ?? asset.provider_id;
  return (
    <View className="flex-row items-center gap-3 rounded-2xl border border-slate-200 bg-white p-4">
      <AssetAvatar symbol={asset.symbol} type={asset.type} />
      <View className="min-w-0 flex-1 gap-1">
        <View className="flex-row items-center gap-2">
          <Text className="shrink text-base font-semibold text-slate-900" numberOfLines={1}>
            {asset.symbol}
          </Text>
          <Tag label={typeLabel} type={asset.type} />
        </View>
        <Text className="text-sm text-slate-500" numberOfLines={1}>
          {asset.name} · {detail}
        </Text>
      </View>
      {adding ? (
        <View className="h-10 w-10 items-center justify-center">
          <ActivityIndicator color={ACCENT} />
        </View>
      ) : added ? (
        <View accessibilityLabel={`${asset.symbol} is on this watchlist`} className="h-10 w-10 items-center justify-center">
          <Check size={20} color={ACCENT} />
        </View>
      ) : (
        <IconButton
          label={`Add ${asset.symbol} ${typeLabel}, ${asset.name}`}
          icon={Plus}
          color="#ffffff"
          className="bg-teal-600"
          disabled={disabled}
          onPress={onAdd}
        />
      )}
    </View>
  );
}
