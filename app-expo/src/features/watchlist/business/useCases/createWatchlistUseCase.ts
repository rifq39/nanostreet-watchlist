import { useMutation } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import { useUpdateWatchlistsCache } from './updateWatchlistsCacheUseCase';
import { watchlistKeys } from './watchlistKeys';

// Same limit as the backend.
export const WATCHLIST_NAME_MAX_LENGTH = 80;

export function useCreateWatchlist() {
  const updateWatchlistsCache = useUpdateWatchlistsCache();
  return useMutation({
    mutationKey: watchlistKeys.create,
    mutationFn: (name: string) => watchlistApi.create(name.trim()),
    // The list is newest first.
    onSuccess: (created) =>
      updateWatchlistsCache((list, pageIndex) => (pageIndex === 0 ? [{ ...created, items: [] }, ...list] : list)),
  });
}
