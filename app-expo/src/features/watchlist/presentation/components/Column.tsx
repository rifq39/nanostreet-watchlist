import type { ReactNode } from 'react';
import { View } from 'react-native';

/** Keeps content at a readable width on tablets and the web. */
export function Column({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <View className={`w-full max-w-xl self-center ${className}`}>{children}</View>;
}
