import { useMutation, useQueryClient } from '@tanstack/react-query';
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
      if (pages?.[pages.length - 1].next_offset == null) return watchlistApi.reorderItems(id, assetIds);
      // The backend needs every id, so add the ones on pages that are not loaded.
      const saved = await watchlistApi.listItems(id);
      const rest = saved.map((item) => item.asset_id).filter((assetId) => !assetIds.includes(assetId));
      return watchlistApi.reorderItems(id, [...assetIds, ...rest]);
    },
    // Move the item right away, and put it back if saving fails.
    onMutate: async (assetIds) => {
      const previous = cachedPages()?.flatMap((page) => page.items.map((item) => item.asset_id)) ?? [];
      await updateDetailCache((items) => inOrder(items, assetIds));
      return { previous };
    },
    onError: (_, __, context) => {
      if (context) return updateDetailCache((items) => inOrder(items, context.previous));
    },
    onSuccess: (saved) => {
      const order = saved.map((item) => item.asset_id);
      return updateDetailCache((items) =>
        inOrder(items, order).map((item) => ({ ...item, position: order.indexOf(item.asset_id) })),
      );
    },
  });
}
