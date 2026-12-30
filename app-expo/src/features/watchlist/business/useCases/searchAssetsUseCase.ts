import { useInfiniteQuery } from '@tanstack/react-query';
import { mapSearchPages } from '../../data/mappers';
import { watchlistApi } from '../../service/watchlistApi';
import { PAGE_SIZE } from './listWatchlistsUseCase';
import { watchlistKeys } from './watchlistKeys';

export function useSearchAssets(query: string) {
  const q = query.trim();
  return useInfiniteQuery({
    queryKey: watchlistKeys.search(q),
    initialPageParam: 0,
    queryFn: ({ pageParam }) => watchlistApi.search(q, { limit: PAGE_SIZE, offset: pageParam }),
    getNextPageParam: (lastPage) => lastPage.next_offset ?? undefined,
    select: (data) => mapSearchPages(data.pages),
    enabled: q.length > 0,
    // Reuse complete results for a minute to spare the providers' rate limits.
    staleTime: (search) => (search.state.data?.pages.some((page) => page.provider_errors.length) ? 0 : 60_000),
  });
}
