import { ArrowDown, ArrowUp, Minus, Trash2, TrendingDown, TrendingUp } from 'lucide-react-native';
import { Text, View } from 'react-native';
import type { WatchlistItemView } from '../../business/models';
import { formatPercent, formatPrice } from '../format';
import { AssetAvatar } from './AssetAvatar';
import { IconButton } from './IconButton';
import { Tag } from './Tag';
import { ASSET_STYLES, BASIS_LABELS, TREND_STYLES } from './theme';

const TREND_ICONS = { up: TrendingUp, down: TrendingDown, flat: Minus };

type EditActions = {
  disabled: boolean;
  onMoveUp?: () => void;
  onMoveDown?: () => void;
  onRemove: () => void;
};

export function WatchlistItemCard({ item, edit }: { item: WatchlistItemView; edit?: EditActions }) {
  const typeLabel = ASSET_STYLES[item.type].label;
  const name = `${item.symbol} ${typeLabel}`;
  const trend = item.trend && TREND_STYLES[item.trend];
  const TrendIcon = item.trend && TREND_ICONS[item.trend];

  return (
    <View
      className={`gap-3 rounded-2xl border bg-white p-4 ${!edit && item.missingReason ? 'border-amber-300' : 'border-slate-200'}`}
    >
      <View className="flex-row items-center gap-3">
        <AssetAvatar symbol={item.symbol} type={item.type} />
        <View className="min-w-0 flex-1 gap-0.5">
          <Text className="text-base font-semibold text-slate-900" numberOfLines={1}>
            {item.symbol}
          </Text>
          <Text className="text-sm text-slate-500" numberOfLines={1}>
            {item.name}
          </Text>
          {edit && (
            <View className="mt-1 flex-row">
              <Tag label={typeLabel} type={item.type} />
            </View>
          )}
        </View>

        {edit ? (
          <View className="flex-row gap-2">
            <IconButton label={`Move ${name} up`} icon={ArrowUp} disabled={edit.disabled || !edit.onMoveUp} onPress={() => edit.onMoveUp?.()} />
            <IconButton label={`Move ${name} down`} icon={ArrowDown} disabled={edit.disabled || !edit.onMoveDown} onPress={() => edit.onMoveDown?.()} />
            <IconButton label={`Remove ${name}`} icon={Trash2} color="#b91c1c" className="bg-red-50" disabled={edit.disabled} onPress={edit.onRemove} />
          </View>
        ) : (
          <View className="max-w-[50%] items-end gap-1">
            {item.latest_price != null ? (
              <Text className="text-right text-base font-bold text-slate-900">
                {formatPrice(item.latest_price, item.currency)}
              </Text>
            ) : (
              <Text className="text-sm font-semibold text-slate-500">No price</Text>
            )}
            {item.daily_change_percent != null && trend && TrendIcon ? (
              <View className={`flex-row items-center gap-1 rounded-md px-2 py-0.5 ${trend.box}`}>
                <TrendIcon size={12} color={trend.icon} />
                <Text className={`text-xs font-semibold ${trend.text}`}>{formatPercent(item.daily_change_percent)}</Text>
              </View>
            ) : (
              <Text className="text-xs text-slate-500">No daily change</Text>
            )}
          </View>
        )}
      </View>
      {!edit && (
        <View className="flex-row items-center justify-between gap-3 border-t border-slate-100 pt-3">
          <Tag label={typeLabel} type={item.type} />
          <Text className="text-xs text-slate-500">{BASIS_LABELS[item.daily_change_basis]}</Text>
        </View>
      )}
      {!edit && item.missingReason && (
        <Text className="rounded-lg bg-amber-50 px-3 py-2 text-xs text-amber-800">{item.missingReason}</Text>
      )}
    </View>
  );
}
