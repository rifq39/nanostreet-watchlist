import { useLocalSearchParams } from 'expo-router';
import { WatchlistDetailScreen } from '@/features/watchlist/presentation/screens/WatchlistDetailScreen';

export default function WatchlistRoute() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <WatchlistDetailScreen key={id} id={Number(id)} />;
}
