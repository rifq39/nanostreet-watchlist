import { useInfiniteQuery, type InfiniteData } from '@tanstack/react-query';
import { mapWatchlistPages } from '../../data/mappers';
import { watchlistApi } from '../../service/watchlistApi';
import type { WatchlistDetail, WatchlistSort } from '../models';
import { PAGE_SIZE } from './listWatchlistsUseCase';
import { watchlistKeys } from './watchlistKeys';

export type WatchlistDetailPages = InfiniteData<WatchlistDetail, number>;

export function useWatchlist(id: number, sort: WatchlistSort = 'saved', enabled = true) {
  return useInfiniteQuery({
    queryKey: watchlistKeys.sortedDetail(id, sort),
    initialPageParam: 0,
    queryFn: ({ pageParam }) => watchlistApi.get(id, { limit: PAGE_SIZE, offset: pageParam, sort }),
    getNextPageParam: (lastPage) => lastPage.next_offset ?? undefined,
    select: (data) => mapWatchlistPages(data.pages),
    enabled,
  });
}
