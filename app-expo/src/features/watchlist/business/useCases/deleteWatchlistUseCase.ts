import { useMutation, useQueryClient } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import { useUpdateWatchlistsCache } from './updateWatchlistsCacheUseCase';
import { watchlistKeys } from './watchlistKeys';

export function useDeleteWatchlist() {
  const client = useQueryClient();
  const updateWatchlistsCache = useUpdateWatchlistsCache();
  return useMutation({
    mutationKey: watchlistKeys.delete,
    mutationFn: (id: number) => watchlistApi.remove(id),
    onSuccess: (_, id) => {
      // SQLite can reuse an id, so drop the cached detail.
      client.removeQueries({ queryKey: watchlistKeys.detail(id) });
      return updateWatchlistsCache((list) => list.filter((item) => item.id !== id));
    },
  });
}
