import { ActivityIndicator, Text, View } from 'react-native';
import { Button } from './Button';
import { ACCENT } from './theme';

type LoadMoreFooterProps = { loading: boolean; failed: boolean; noun: string; onRetry: () => void };

/** Shown under a paged list while the next page loads or after it fails. */
export function LoadMoreFooter({ loading, failed, noun, onRetry }: LoadMoreFooterProps) {
  if (loading) return <ActivityIndicator color={ACCENT} className="py-4" />;
  if (!failed) return null;
  return (
    <View className="items-center gap-2 py-2">
      <Text className="text-sm text-red-700">Could not load more {noun}</Text>
      <Button label="Try again" variant="secondary" onPress={onRetry} />
    </View>
  );
}
