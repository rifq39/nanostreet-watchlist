import { useMutation } from '@tanstack/react-query';
import { watchlistApi } from '../../service/watchlistApi';
import { useUpdateWatchlistDetailCache } from './updateWatchlistDetailCacheUseCase';
import { watchlistKeys } from './watchlistKeys';

export function useRemoveWatchlistItem(id: number) {
  const updateDetailCache = useUpdateWatchlistDetailCache(id);
  return useMutation({
    mutationKey: watchlistKeys.removeItem,
    mutationFn: (assetId: string) => watchlistApi.removeItem(id, assetId),
    onSuccess: (_, assetId) => updateDetailCache((items) => items.filter((item) => item.asset_id !== assetId), -1),
  });
}
