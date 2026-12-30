import { useMutation, useQueryClient } from '@tanstack/react-query';
import { HttpError } from '@/infrastructure/http/client';
import { watchlistApi } from '../../service/watchlistApi';
import type { WatchlistItem } from '../models';
import type { WatchlistDetailPages } from './getWatchlistUseCase';
import { useUpdateWatchlistDetailCache } from './updateWatchlistDetailCacheUseCase';
import { watchlistKeys } from './watchlistKeys';

/** Puts items in the given order and keeps their prices. Unlisted items stay at the end. */
function inOrder<T extends WatchlistItem>(items: T[], assetIds: string[]): T[] {
  const rank = (item: T) => {
    const index = assetIds.indexOf(item.asset_id);
    return index === -1 ? assetIds.length : index;
  };
  return [...items].sort((a, b) => rank(a) - rank(b));
}

export function useReorderWatchlistItems(id: number) {
  const client = useQueryClient();
  const updateDetailCache = useUpdateWatchlistDetailCache(id);
  const cachedPages = () => client.getQueryData<WatchlistDetailPages>(watchlistKeys.sortedDetail(id, 'saved'))?.pages;

  return useMutation({
    mutationKey: watchlistKeys.reorderItems,
    mutationFn: async (assetIds: string[]) => {
      const pages = cachedPages();
      const last = pages?.[pages.length - 1];
      if (last?.next_offset == null) return watchlistApi.reorderItems(id, assetIds);
      // The backend needs every id, so add the ones on pages that are not loaded.
      const saved = (await watchlistApi.listItems(id)).map((item) => item.asset_id);
      const loaded = saved.slice(0, assetIds.length);
      if (saved.length !== last.total || loaded.some((assetId) => !assetIds.includes(assetId))) {
        throw new HttpError('This watchlist changed on another device', 409);
      }
      return watchlistApi.reorderItems(id, [...assetIds, ...saved.slice(assetIds.length)]);
    },
    // Move the item right away, and put it back if saving fails.
    onMutate: async (assetIds) => {
      const previous = cachedPages()?.flatMap((page) => page.items.map((item) => item.asset_id)) ?? [];
      await updateDetailCache((items) => inOrder(items, assetIds));
      return { previous };
    },
    onError: async (error, _, context) => {
      if (context) await updateDetailCache((items) => inOrder(items, context.previous));
      // Another device edited this watchlist, so show its current state.
      if (error instanceof HttpError && error.status === 409) {
        await client.invalidateQueries({ queryKey: watchlistKeys.list });
      }
    },
    onSuccess: (saved) => {
      const order = saved.map((item) => item.asset_id);
      return updateDetailCache((items) =>
        inOrder(items, order).map((item) => ({ ...item, position: order.indexOf(item.asset_id) })),
      );
    },
  });
}
