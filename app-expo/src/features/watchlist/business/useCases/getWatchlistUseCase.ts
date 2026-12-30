import { useQuery } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import { watchlistKeys } from './watchlistKeys';

export function useWatchlist(id: number) {
  return useQuery({ queryKey: watchlistKeys.detail(id), queryFn: () => watchlistApi.get(id) });
}
