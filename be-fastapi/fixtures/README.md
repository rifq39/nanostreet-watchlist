# Captured fixtures

Real responses from Yahoo Finance and CoinGecko, all captured on 2026-12-30.

## `yahoo-chart-aapl.json`

`GET /v8/finance/chart/AAPL?interval=1d&range=5d`

`chartPreviousClose` looked like yesterday's close, but it was 342.01, the close before the 5-day range began. Using it would have shown AAPL up 0.41%, while Yahoo itself reported -0.105%. The response has no `previousClose` field.

So the backend takes the previous price from the daily bars: the close of the last session before the latest price, which was 343.76 here. The bars also skip Christmas and the weekend, and each one is stamped at the market open (14:30 UTC). That is why the previous price is dated at the start of its session.

`yahoo-chart-brk-b.json` shows the same pattern.

## `yahoo-search-brk.b.json` and `yahoo-search-brk-b.json`

`GET /v1/finance/search?q=BRK.B` and `q=BRK-B`

Searching `BRK.B` returned a YieldMax ETF and six option contracts, but not Berkshire Hathaway class B. Yahoo only knows the share as `BRK-B`.

So search also tries the hyphen form and puts exact matches first. The backend stores `BRK-B` and shows `BRK.B`. Only US class shares are rewritten, because other dots such as `BRK2.L` are exchange codes.

## `yahoo-search-apple.json`

`GET /v1/finance/search?q=apple`

Three of the seven results were futures, like `SAAPL=F`. The backend keeps only equities and ETFs. The same company also appeared on several exchanges, so each result includes its exchange.

## `coingecko-search-eth.json`

`GET /search?query=eth`

The search matches loosely. Tether came second, right after Ethereum. The backend lifts exact symbol matches to the top and shows the market cap rank to help tell coins apart.

## `coingecko-market-chart-ethereum.json`

`GET /coins/ethereum/market_chart?vs_currency=usd&days=2`

Prices come as `[milliseconds, price]` pairs, one per hour, plus a final point at the current time. There is no daily close, so the backend compares the last point with the one closest to 24 hours earlier. It asks for two days so that point is always inside the range.

## `yahoo-search-empty.json`

`GET /v1/finance/search?q=AAPL&quotesCount=10&newsCount=0`

Yahoo answered HTTP 200 with no quotes for AAPL, even though the same search normally returns Apple first. The body looks exactly like a search that really has no matches, and Yahoo's cache can keep it for up to 10 minutes.

So the backend retries an empty search once. The retry adds `listsCount=0`, which changes the URL without changing the quotes. If that is empty too, the search has no stock results. If the retry fails, the response reports a Yahoo error.
