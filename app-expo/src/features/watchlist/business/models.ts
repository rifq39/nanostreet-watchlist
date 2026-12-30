import type { WatchlistDetail, WatchlistDetailItem } from '@/data/api/generated';

// Models for this feature, generated from openapi.json by `make generate-api`.
export type {
  Asset,
  AssetType,
  DailyChangeBasis,
  ProviderError,
  SearchResponse,
  Watchlist,
  WatchlistDetail,
  WatchlistDetailItem,
  WatchlistItem,
  WatchlistSort,
  WatchlistSummary,
} from '@/data/api/generated';

// Screen models for the detail page. They keep every generated field and add
// only what the screen needs to show missing data.
export type Trend = 'up' | 'down' | 'flat';

export type WatchlistItemView = WatchlistDetailItem & {
  /** null when there is no daily change. */
  trend: Trend | null;
  /** Why the price or daily change is missing, or null when nothing is missing. */
  missingReason: string | null;
};

export type WatchlistDetailView = Omit<WatchlistDetail, 'items'> & {
  items: WatchlistItemView[];
  /** How many items are missing a price or a daily change. */
  missingCount: number;
  /** True when a provider failed, so trying again may help. */
  canRetry: boolean;
};
