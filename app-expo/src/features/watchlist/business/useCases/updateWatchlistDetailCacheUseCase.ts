import { useQueryClient } from '@tanstack/react-query';
import type { WatchlistDetailItem, WatchlistItem } from '../models';
import type { WatchlistDetailPages } from './getWatchlistUseCase';
import { useUpdateWatchlistsCache } from './updateWatchlistsCacheUseCase';
import { watchlistKeys } from './watchlistKeys';

/** Returns a function that edits the cached items of one watchlist, here and in the list. */
export function useUpdateWatchlistDetailCache(id: number) {
  const client = useQueryClient();
  const updateWatchlistsCache = useUpdateWatchlistsCache();
  return async (change: <T extends WatchlistItem>(items: T[]) => T[], totalChange = 0) => {
    const queryKey = watchlistKeys.sortedDetail(id, 'saved');
    await client.cancelQueries({ queryKey: watchlistKeys.detail(id) });
    // The sorted copy and the saved ids are out of date now.
    client.removeQueries({ queryKey: watchlistKeys.sortedDetail(id, 'daily_change') });
    client.removeQueries({ queryKey: watchlistKeys.items(id) });

    client.setQueryData<WatchlistDetailPages>(queryKey, (data) => {
      if (!data) return data;
      const last = data.pages[data.pages.length - 1];
      const items: WatchlistDetailItem[] = change(data.pages.flatMap((page) => page.items));
      // Merge into one page so the next page starts right after the loaded items.
      const next_offset = last.next_offset == null ? null : items.length;
      return { pages: [{ ...last, items, total: last.total + totalChange, next_offset }], pageParams: [0] };
    });
    await updateWatchlistsCache((list) =>
      list.map((watchlist) => (watchlist.id === id ? { ...watchlist, items: change(watchlist.items) } : watchlist)),
    );
  };
}
