import type { ProviderError, SearchResponse, WatchlistDetail, WatchlistDetailItem } from '@/data/api/generated';
import type { Trend, WatchlistDetailView, WatchlistItemView } from '../business/models';

const PROVIDER_NAMES: Record<string, string> = { yahoo: 'Yahoo Finance', coingecko: 'CoinGecko' };

/** "yahoo returned HTTP 500" becomes "Yahoo Finance returned HTTP 500". */
export function mapProviderError({ provider, message }: ProviderError): string {
  const name = PROVIDER_NAMES[provider] ?? provider;
  return message.startsWith(`${provider} `) ? name + message.slice(provider.length) : `${name}: ${message}`;
}

function toTrend(change: number | null): Trend | null {
  if (change == null) return null;
  if (change > 0) return 'up';
  if (change < 0) return 'down';
  return 'flat';
}

function toMissingReason(item: WatchlistDetailItem): string | null {
  if (item.error) return mapProviderError(item.error);
  if (item.latest_price == null) return 'No price available';
  if (item.daily_change_percent == null) return 'No earlier price to compare with';
  return null;
}

export function mapWatchlistItem(item: WatchlistDetailItem): WatchlistItemView {
  return { ...item, trend: toTrend(item.daily_change_percent), missingReason: toMissingReason(item) };
}

export function mapWatchlistDetail(detail: WatchlistDetail): WatchlistDetailView {
  const items = detail.items.map(mapWatchlistItem);
  return {
    ...detail,
    items,
    missingCount: items.filter((item) => item.missingReason !== null).length,
    canRetry: items.some((item) => item.error !== null),
  };
}

/** Drops repeats, which can happen when the data changes between two pages. */
function uniqueBy<T>(rows: T[], key: (row: T) => string): T[] {
  return [...new Map(rows.map((row) => [key(row), row])).values()];
}

export function mapWatchlistPages(pages: WatchlistDetail[]): WatchlistDetailView {
  const items = uniqueBy(pages.flatMap((page) => page.items), (item) => item.asset_id);
  return mapWatchlistDetail({ ...pages[pages.length - 1], items });
}

export function mapSearchPages(pages: SearchResponse[]): SearchResponse {
  return {
    ...pages[pages.length - 1],
    results: uniqueBy(pages.flatMap((page) => page.results), (asset) => asset.id),
    provider_errors: uniqueBy(pages.flatMap((page) => page.provider_errors), (error) => error.provider),
  };
}
