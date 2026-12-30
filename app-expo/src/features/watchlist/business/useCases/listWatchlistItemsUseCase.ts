import { useQuery } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import { watchlistKeys } from './watchlistKeys';

/** Every saved item without prices, used to mark search results that are already added. */
export function useWatchlistItems(id: number, enabled: boolean) {
  return useQuery({
    queryKey: watchlistKeys.items(id),
    queryFn: () => watchlistApi.listItems(id),
    enabled,
  });
}
