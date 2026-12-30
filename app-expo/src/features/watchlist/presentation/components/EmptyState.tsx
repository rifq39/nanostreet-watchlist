import { List } from 'lucide-react-native';
import { Text, View } from 'react-native';

export function EmptyState({ title, message }: { title: string; message: string }) {
  return (
    <View className="items-center gap-2 rounded-2xl border-2 border-dashed border-slate-300 px-6 py-12">
      <View className="mb-2 h-14 w-14 items-center justify-center rounded-full bg-white">
        <List size={26} color="#64748b" />
      </View>
      <Text className="text-lg font-semibold text-slate-800">{title}</Text>
      <Text className="max-w-xs text-center text-sm text-slate-500">{message}</Text>
    </View>
  );
}
