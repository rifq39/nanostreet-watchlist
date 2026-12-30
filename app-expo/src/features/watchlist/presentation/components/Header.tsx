import { router } from 'expo-router';
import { ArrowLeft, TrendingUp } from 'lucide-react-native';
import type { ReactNode } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Column } from './Column';

type HeaderProps = { title: string; subtitle?: string; showBack?: boolean; children?: ReactNode };

export function Header({ title, subtitle, showBack, children }: HeaderProps) {
  const insets = useSafeAreaInsets();
  return (
    <View className="bg-slate-900" style={{ paddingTop: insets.top }}>
      <Column className="gap-5 px-5 pb-6 pt-5">
        <View className="flex-row items-center gap-3">
          {showBack ? (
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Back"
              onPress={() => (router.canGoBack() ? router.back() : router.replace('/'))}
              className="h-11 w-11 items-center justify-center rounded-full bg-slate-800 active:bg-slate-700"
            >
              <ArrowLeft color="#ffffff" />
            </Pressable>
          ) : (
            <View className="h-11 w-11 items-center justify-center rounded-2xl bg-teal-500">
              <TrendingUp size={22} color="#ffffff" />
            </View>
          )}
          <View className="flex-1">
            <Text accessibilityRole="header" className="text-2xl font-bold text-white" numberOfLines={1}>
              {title}
            </Text>
            {subtitle && <Text className="text-sm text-slate-400">{subtitle}</Text>}
          </View>
        </View>
        {children}
      </Column>
    </View>
  );
}
