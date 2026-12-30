import { Search, X } from 'lucide-react-native';
import { Pressable, TextInput, View } from 'react-native';

export function SearchInput({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return (
    <View className="h-12 flex-row items-center gap-3 rounded-xl border border-slate-700 bg-slate-800 px-4">
      <Search size={18} color="#94a3b8" />
      <TextInput
        accessibilityLabel="Search stocks or crypto"
        placeholder="Search stocks or crypto to add"
        placeholderTextColor="#94a3b8"
        value={value}
        onChangeText={onChange}
        autoCapitalize="none"
        autoCorrect={false}
        returnKeyType="search"
        className="h-full min-w-0 flex-1 text-base text-white"
      />
      {value.length > 0 && (
        <Pressable accessibilityRole="button" accessibilityLabel="Clear search" onPress={() => onChange('')} hitSlop={10}>
          <X size={18} color="#cbd5e1" />
        </Pressable>
      )}
    </View>
  );
}
