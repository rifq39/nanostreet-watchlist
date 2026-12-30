import { TriangleAlert, X } from 'lucide-react-native';
import { Pressable, Text, View } from 'react-native';

export function ErrorBanner({ message, onDismiss }: { message: string; onDismiss: () => void }) {
  return (
    <View accessibilityRole="alert" className="flex-row items-center gap-3 rounded-xl bg-red-50 p-3">
      <TriangleAlert size={18} color="#b91c1c" />
      <Text className="flex-1 text-sm text-red-800">{message}</Text>
      <Pressable accessibilityRole="button" accessibilityLabel="Dismiss" onPress={onDismiss} hitSlop={10}>
        <X size={18} color="#b91c1c" />
      </Pressable>
    </View>
  );
}
