import { useInfiniteQuery, type InfiniteData } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import type { WatchlistSummary } from '../models';
import { watchlistKeys } from './watchlistKeys';

export const WATCHLISTS_PAGE_SIZE = 10;

type Cursor = number | undefined;
type WatchlistPage = { watchlists: WatchlistSummary[]; nextCursor: Cursor };
export type WatchlistPages = InfiniteData<WatchlistPage, Cursor>;

export function useWatchlists() {
  return useInfiniteQuery({
    queryKey: watchlistKeys.list,
    initialPageParam: undefined as Cursor,
    queryFn: async ({ pageParam }): Promise<WatchlistPage> => {
      const watchlists = await watchlistApi.list({ limit: WATCHLISTS_PAGE_SIZE, before_id: pageParam });
      // Saved here so deleting a cached watchlist does not hide the next page.
      const isFull = watchlists.length === WATCHLISTS_PAGE_SIZE;
      return { watchlists, nextCursor: isFull ? watchlists[watchlists.length - 1].id : undefined };
    },
    getNextPageParam: (lastPage) => lastPage.nextCursor,
    select: (data) => data.pages.flatMap((page) => page.watchlists),
  });
}
