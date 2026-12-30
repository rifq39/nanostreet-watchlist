import type { ReactNode } from 'react';
import { View } from 'react-native';

export function Screen({ children }: { children: ReactNode }) {
  return <View className="flex-1 bg-slate-100">{children}</View>;
}
