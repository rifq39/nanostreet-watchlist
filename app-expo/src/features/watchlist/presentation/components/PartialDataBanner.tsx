import { CloudOff, RefreshCw } from 'lucide-react-native';
import { ActivityIndicator, Pressable, Text, View } from 'react-native';

type PartialDataBannerProps = { title: string; message: string; retrying?: boolean; onRetry?: () => void };

/** Some data loaded and some did not. Amber, so it differs from a full error. */
export function PartialDataBanner({ title, message, retrying, onRetry }: PartialDataBannerProps) {
  return (
    <View accessibilityRole="alert" className="flex-row gap-3 rounded-xl border-l-4 border-amber-500 bg-amber-100 p-4">
      <CloudOff size={22} color="#92400e" />
      <View className="flex-1 gap-1">
        <Text className="text-sm font-bold text-amber-900">{title}</Text>
        <Text className="text-sm text-amber-800">{message}</Text>
        {onRetry && (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Retry missing data"
            accessibilityState={{ disabled: !!retrying }}
            disabled={retrying}
            onPress={onRetry}
            hitSlop={8}
            className="mt-1 flex-row items-center gap-2 self-start py-1 active:opacity-70"
          >
            {retrying ? <ActivityIndicator size="small" color="#92400e" /> : <RefreshCw size={14} color="#92400e" />}
            <Text className="text-sm font-bold text-amber-900">{retrying ? 'Retrying…' : 'Retry'}</Text>
          </Pressable>
        )}
      </View>
    </View>
  );
}
