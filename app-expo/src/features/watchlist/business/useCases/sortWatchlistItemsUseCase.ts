import type { WatchlistDetailItem, WatchlistSort } from '../models';

/**
 * Returns the items in display order. The input keeps its saved order, so
 * switching back to 'saved' loses nothing. This runs on loaded data, so it
 * needs no query.
 */
export function sortWatchlistItems<T extends WatchlistDetailItem>(items: T[], mode: WatchlistSort): T[] {
  if (mode === 'saved') return items;
  // Highest first. Items without a daily change go last, because they cannot
  // be ranked. Ties keep their saved order.
  return [...items].sort((a, b) => {
    const x = a.daily_change_percent;
    const y = b.daily_change_percent;
    if (x == null || y == null) return (x == null ? 1 : 0) - (y == null ? 1 : 0);
    return y - x;
  });
}
