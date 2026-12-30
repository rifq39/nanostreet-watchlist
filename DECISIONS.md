# Decisions

## What identifies an asset

An asset id is `{type}:{provider_id}`, like `stock:BRK-B` or `crypto:ethereum`. Stocks use the Yahoo symbol and crypto uses the CoinGecko id. A ticker alone is not unique, since ETH is both a coin and an ETF, and several coins can share a ticker. The symbol shown to the user is stored separately, so `BRK-B` on Yahoo appears as `BRK.B`. Watchlists use integer ids because the backend creates them.

## Daily change

Daily change is `(latest - previous) / previous * 100`. Only the backend calculates it.

- **Stocks:** the latest regular-session price compared with the close of the previous trading session. I read that close from Yahoo's daily bars, because `chartPreviousClose` is the close before the whole chart range.
- **Crypto:** the latest price compared with the price about 24 hours earlier, since crypto has no market close. For one coin I take the closest `market_chart` point within 2 hours of that mark. For several coins I derive it from the 24h percentage in `/coins/markets`.

This can mislead in a few ways. On a weekend a stock still shows Friday's move, and on Monday it is compared with Friday. After-hours trading is left out. Sorting by daily change mixes these two definitions, so each card says which one it uses. Assets with no daily change go last because they can't be ranked. A missing price stays `null` and is never shown as 0.

## Upstream load (E2)

With 20 stocks and 10 coins, the first open made **2** upstream requests and an immediate second open made **0**. I measured this on the real providers with `make -C be-fastapi measure`. One Yahoo `/v7/finance/spark` call covers 20 stocks and one CoinGecko `/coins/markets` call covers the coins. Prices are cached for 60 seconds, and failures are not cached. If a batch endpoint is unavailable, I fall back to one request per asset.

## Other choices

- **Safe reorder (E1):** a reorder must contain exactly the saved assets. Otherwise the backend returns 409 and the app reloads the list.
- **Pagination:** list endpoints accept `limit`, and the app loads 10 at a time with `useInfiniteQuery`. Without `limit` everything is returned. When some items are not loaded yet, the backend does the sorting.
- **App structure:** models come from the generated OpenAPI types, so I don't keep a second copy. Each use case is one file with its own TanStack Query hook and key. The mapper only adds what the screen needs for missing data.
- **Yahoo search:** Yahoo sometimes returns an empty result with no error, so I retry an empty search once.
- **Setup:** the backend runs in Docker, each project has a Makefile, and provider options such as `vs_currency` are query params with defaults.

## One thing AI got wrong

The AI added a separate `/quotes` endpoint for prices. I noticed it while reviewing the routers and couldn't find it in the requirements. The watchlist detail endpoint already returns prices and daily change, so I removed `/quotes` and kept `QuoteService` for the calculation.

## Skipped, and next

I finished all core and extended requirements. I skipped drag-and-drop reordering in favor of up and down buttons, and I only tested the app in the browser and the iOS simulator. Next I would test on real iOS and Android devices, show the price timestamps in the app, and detect conflicts when another phone only changed the order.
