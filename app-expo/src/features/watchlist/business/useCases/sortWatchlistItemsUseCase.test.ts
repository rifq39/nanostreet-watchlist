import type { WatchlistDetailItem } from '../models';
import { sortWatchlistItems } from './sortWatchlistItemsUseCase';

const item = (symbol: string, change: number | null) =>
  ({ symbol, daily_change_percent: change }) as WatchlistDetailItem;
const symbols = (items: WatchlistDetailItem[]) => items.map((i) => i.symbol);

const saved = [item('NONE', null), item('DOWN', -3), item('FLAT', 0), item('UP', 5), item('NONE2', null)];

test('sorts by daily change, highest first, with missing values last', () => {
  expect(symbols(sortWatchlistItems(saved, 'daily_change'))).toEqual(['UP', 'FLAT', 'DOWN', 'NONE', 'NONE2']);
});

test('switching back restores the saved order', () => {
  sortWatchlistItems(saved, 'daily_change');
  expect(symbols(sortWatchlistItems(saved, 'saved'))).toEqual(['NONE', 'DOWN', 'FLAT', 'UP', 'NONE2']);
});
