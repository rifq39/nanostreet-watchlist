import type { LucideIcon } from 'lucide-react-native';
import { Pressable, Text } from 'react-native';

const BUTTON_STYLES = {
  primary: { box: 'bg-teal-600', text: 'text-white', icon: '#ffffff' },
  danger: { box: 'bg-red-600', text: 'text-white', icon: '#ffffff' },
  secondary: { box: 'border border-slate-300 bg-white', text: 'text-slate-700', icon: '#334155' },
  plain: { box: 'bg-slate-100', text: 'text-slate-700', icon: '#334155' },
};

type ButtonProps = {
  label: string;
  onPress: () => void;
  variant?: keyof typeof BUTTON_STYLES;
  icon?: LucideIcon;
  disabled?: boolean;
  className?: string;
};

export function Button({ label, onPress, variant = 'primary', icon: Icon, disabled, className = '' }: ButtonProps) {
  const style = BUTTON_STYLES[variant];
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled: !!disabled }}
      disabled={disabled}
      onPress={onPress}
      className={`h-12 flex-row items-center justify-center gap-2 rounded-xl px-5 ${style.box} ${disabled ? 'opacity-40' : 'active:opacity-80'} ${className}`}
    >
      {Icon && <Icon size={18} color={style.icon} />}
      <Text className={`text-base font-semibold ${style.text}`}>{label}</Text>
    </Pressable>
  );
}
