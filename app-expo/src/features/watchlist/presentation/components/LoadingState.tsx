import { ActivityIndicator, Text, View } from 'react-native';
import { ACCENT } from './theme';

export function LoadingState({ message }: { message: string }) {
  return (
    <View className="flex-1 items-center justify-center gap-4 p-6">
      <ActivityIndicator size="large" color={ACCENT} />
      <Text className="text-base text-slate-500">{message}</Text>
    </View>
  );
}
