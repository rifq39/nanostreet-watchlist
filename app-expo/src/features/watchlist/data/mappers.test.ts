import type { WatchlistDetail, WatchlistDetailItem } from '@/data/api/generated';
import { mapSearchPages, mapWatchlistDetail, mapWatchlistPages } from './mappers';

function item(overrides: Partial<WatchlistDetailItem>): WatchlistDetailItem {
  return {
    id: 1,
    watchlist_id: 1,
    asset_id: 'stock:BRK-B',
    type: 'stock',
    symbol: 'BRK.B',
    name: 'Berkshire Hathaway Inc.',
    provider_id: 'BRK-B',
    position: 0,
    created_at: '2026-12-30T00:00:00+00:00',
    latest_price: 510,
    previous_price: 500,
    daily_change_percent: 2,
    latest_dated: '2026-12-29T21:00:00+00:00',
    previous_dated: '2026-12-28T14:30:00+00:00',
    currency: 'USD',
    daily_change_basis: 'previous_close',
    daily_change_definition: 'Change from the previous close.',
    error: null,
    ...overrides,
  };
}

function detail(items: WatchlistDetailItem[]): WatchlistDetail {
  return { id: 1, name: 'Tech', created_at: '', updated_at: '', items, total: items.length, next_offset: null };
}

test('a partial response keeps every item and explains what is missing', () => {
  const view = mapWatchlistDetail(
    detail([
      item({}),
      item({
        asset_id: 'crypto:ethereum',
        type: 'crypto',
        symbol: 'ETH',
        latest_price: null,
        previous_price: null,
        daily_change_percent: null,
        latest_dated: null,
        previous_dated: null,
        currency: null,
        daily_change_basis: 'rolling_24h',
        error: { provider: 'coingecko', message: 'coingecko returned HTTP 429' },
      }),
      item({ asset_id: 'stock:NEW', previous_price: null, daily_change_percent: null }),
    ]),
  );

  const [ok, failed, noChange] = view.items;
  expect(view.items).toHaveLength(3);
  expect(view).toMatchObject({ missingCount: 2, canRetry: true });
  expect(ok).toMatchObject({ symbol: 'BRK.B', trend: 'up', missingReason: null });
  expect(failed).toMatchObject({
    symbol: 'ETH',
    latest_price: null,
    daily_change_percent: null,
    trend: null,
    missingReason: 'CoinGecko returned HTTP 429',
  });
  expect(noChange).toMatchObject({ latest_price: 510, trend: null, missingReason: 'No earlier price to compare with' });
});

test('daily change is taken from the backend as is', () => {
  // These prices imply +2%, so a recalculation would fail this test.
  const [down, flat] = mapWatchlistDetail(
    detail([item({ daily_change_percent: -1.5 }), item({ daily_change_percent: 0 })]),
  ).items;
  expect(down).toMatchObject({ daily_change_percent: -1.5, trend: 'down' });
  expect(mapWatchlistDetail(detail([item({ daily_change_percent: 0 })]))).toMatchObject({ missingCount: 0, canRetry: false });
  expect(flat).toMatchObject({ daily_change_percent: 0, trend: 'flat', missingReason: null });
});

test('pages merge into one list without repeating an item', () => {
  const a = item({ asset_id: 'stock:A' });
  const b = item({ asset_id: 'stock:B' });
  const view = mapWatchlistPages([
    { ...detail([a]), total: 3, next_offset: 1 },
    { ...detail([a, b]), total: 3, next_offset: null },
  ]);
  expect(view.items.map((i) => i.asset_id)).toEqual(['stock:A', 'stock:B']);
  expect(view).toMatchObject({ total: 3, next_offset: null });
});

test('search pages keep a provider error from any page', () => {
  const error = { provider: 'yahoo', message: 'yahoo timed out' };
  const page = { query: 'x', results: [], provider_errors: [error], total: 0, next_offset: null };
  expect(mapSearchPages([page, page, { ...page, provider_errors: [] }]).provider_errors).toEqual([error]);
});
