import { Text, View } from 'react-native';
import type { AssetType } from '../../business/models';
import { ASSET_STYLES } from './theme';

export function AssetAvatar({ symbol, type }: { symbol: string; type: AssetType }) {
  const style = ASSET_STYLES[type];
  return (
    <View className={`h-11 w-11 items-center justify-center rounded-full ${style.box}`}>
      <Text className={`text-base font-bold ${style.text}`}>{Array.from(symbol)[0]}</Text>
    </View>
  );
}
