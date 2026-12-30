import { useMutation, useQueryClient } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import { useUpdateWatchlistsCache } from './updateWatchlistsCacheUseCase';
import { watchlistKeys } from './watchlistKeys';

export function useAddWatchlistItem(id: number) {
  const client = useQueryClient();
  const updateWatchlistsCache = useUpdateWatchlistsCache();
  return useMutation({
    mutationKey: watchlistKeys.addItem,
    mutationFn: (assetId: string) => watchlistApi.addItem(id, assetId),
    onSuccess: async (added) => {
      await updateWatchlistsCache((list) =>
        list.map((watchlist) => (watchlist.id === id ? { ...watchlist, items: [...watchlist.items, added] } : watchlist)),
      );
      client.removeQueries({ queryKey: watchlistKeys.sortedDetail(id, 'daily_change') });
      // The response has no price, so load the detail again.
      await client.invalidateQueries({ queryKey: watchlistKeys.detail(id) });
    },
  });
}
