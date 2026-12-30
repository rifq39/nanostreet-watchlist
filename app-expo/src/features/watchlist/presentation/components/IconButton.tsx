import type { LucideIcon } from 'lucide-react-native';
import { Pressable } from 'react-native';

type IconButtonProps = {
  label: string;
  icon: LucideIcon;
  onPress: () => void;
  color?: string;
  className?: string;
  disabled?: boolean;
};

export function IconButton({
  label,
  icon: Icon,
  onPress,
  color = '#334155',
  className = 'bg-slate-100',
  disabled,
}: IconButtonProps) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled: !!disabled }}
      disabled={disabled}
      onPress={onPress}
      hitSlop={4}
      className={`h-10 w-10 items-center justify-center rounded-full ${disabled ? 'opacity-30' : 'active:opacity-70'} ${className}`}
    >
      <Icon size={18} color={color} />
    </Pressable>
  );
}
