import { TriangleAlert } from 'lucide-react-native';
import { Text, View } from 'react-native';
import { Button } from './Button';
import { Column } from './Column';

export function ErrorState({ title, message, onRetry }: { title: string; message: string; onRetry: () => void }) {
  return (
    <Column className="p-5">
      <View accessibilityRole="alert" className="gap-4 rounded-2xl border border-red-200 bg-red-50 p-5">
        <View className="flex-row gap-3">
          <View className="h-10 w-10 items-center justify-center rounded-full bg-red-100">
            <TriangleAlert color="#b91c1c" />
          </View>
          <View className="flex-1 gap-1">
            <Text className="text-base font-bold text-red-900">{title}</Text>
            <Text className="text-sm text-red-700">{message}</Text>
          </View>
        </View>
        <Button label="Try again" variant="danger" onPress={onRetry} />
      </View>
    </Column>
  );
}
