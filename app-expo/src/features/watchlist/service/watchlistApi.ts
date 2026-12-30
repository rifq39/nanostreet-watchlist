import type {
  ListWatchlistsWatchlistsGetData,
  SearchAssetsSearchGetData,
  SearchResponse,
  Watchlist,
  WatchlistCreate,
  WatchlistDetail,
  WatchlistItem,
  WatchlistItemCreate,
  WatchlistItemsOrder,
  WatchlistSummary,
} from '@/data/api/generated';
import { request } from '@/infrastructure/http/client';

export const watchlistApi = {
  list: (query?: ListWatchlistsWatchlistsGetData['query']) =>
    request<WatchlistSummary[]>('/watchlists', { query }),

  get: (id: number) => request<WatchlistDetail>(`/watchlists/${id}`),

  create: (name: string) =>
    request<Watchlist>('/watchlists', {
      method: 'POST',
      body: { name } satisfies WatchlistCreate,
    }),

  remove: (id: number) => request<void>(`/watchlists/${id}`, { method: 'DELETE' }),

  search: (q: string) =>
    request<SearchResponse>('/search', {
      query: { q } satisfies SearchAssetsSearchGetData['query'],
    }),

  addItem: (id: number, assetId: string) =>
    request<WatchlistItem>(`/watchlists/${id}/items`, {
      method: 'POST',
      body: { asset_id: assetId } satisfies WatchlistItemCreate,
    }),

  removeItem: (id: number, assetId: string) =>
    request<void>(`/watchlists/${id}/items/${encodeURIComponent(assetId)}`, { method: 'DELETE' }),

  reorderItems: (id: number, assetIds: string[]) =>
    request<WatchlistItem[]>(`/watchlists/${id}/items/order`, {
      method: 'PUT',
      body: { asset_ids: assetIds } satisfies WatchlistItemsOrder,
    }),
};
