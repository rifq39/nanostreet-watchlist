import { Text, View } from 'react-native';
import type { AssetType } from '../../business/models';
import { ASSET_STYLES } from './theme';

export function Tag({ label, type }: { label: string; type?: AssetType }) {
  const style = type ? ASSET_STYLES[type] : { box: 'bg-slate-100', text: 'text-slate-600' };
  return (
    <View className={`rounded-md px-2 py-0.5 ${style.box}`}>
      <Text className={`text-xs font-semibold ${style.text}`}>{label}</Text>
    </View>
  );
}
