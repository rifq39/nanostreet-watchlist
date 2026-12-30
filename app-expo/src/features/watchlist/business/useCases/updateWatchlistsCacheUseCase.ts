import { useQueryClient } from '@tanstack/react-query';
import type { WatchlistSummary } from '../models';
import type { WatchlistPages } from './listWatchlistsUseCase';
import { watchlistKeys } from './watchlistKeys';

/** Returns a function that edits each cached page of watchlists. */
export function useUpdateWatchlistsCache() {
  const client = useQueryClient();
  return async (change: (list: WatchlistSummary[], pageIndex: number) => WatchlistSummary[]) => {
    // Stop an older fetch from overwriting this change.
    await client.cancelQueries({ queryKey: watchlistKeys.list, exact: true });
    client.setQueryData<WatchlistPages>(
      watchlistKeys.list,
      (data) =>
        data && {
          ...data,
          pages: data.pages.map((page, index) => ({ ...page, watchlists: change(page.watchlists, index) })),
        },
    );
  };
}
