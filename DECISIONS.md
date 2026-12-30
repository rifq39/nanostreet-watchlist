# Decisions

## What identifies an asset

I identify an asset as `{type}:{provider_id}`. For stocks the provider id is the Yahoo symbol, like `stock:BRK-B` or `stock:ETH`. For crypto it is the CoinGecko id, like `crypto:ethereum`. I keep a separate display symbol, so the user can still see `BRK.B` even though Yahoo wants `BRK-B`.

I did not use the ticker alone. ETH the coin and ETH the stock can share the same letters, but they are not the same thing. CoinGecko ids are also safer if a coin ticker gets reused.

Watchlist ids are separate. Those are integers from SQLite, because the backend creates them. They are not Yahoo or CoinGecko ids.

## Daily change

For stocks I take the latest price from Yahoo `regularMarketPrice`, dated with `regularMarketTime`. The previous price is the last finished regular-session close before that date. Daily change is `(latest - previous) / previous * 100`. I do not use `chartPreviousClose`. On the AAPL chart I captured, that number was the close at the start of the 5-day range, not yesterday.

Crypto has no market close on CoinGecko. I use the last `market_chart` price as latest, and the point closest to 24 hours earlier as previous. The percent formula is the same.

This can still confuse someone. A stock “day” follows the last regular session, so a Monday morning price is compared with Friday. Crypto never closes, so a 24-hour move is not the same as a calendar day. After hours the stock price can sit still while the coin keeps moving. If a price is missing I leave it empty. I do not turn it into `0`.

## E2

I did not do E2, so I have no upstream request counts.

## One thing AI got wrong

I used AI, and it assumed searching Yahoo for `BRK.B` would return Berkshire class B. When I called the real API, the results were options and a YieldMax ETF, not `BRK-B`. The chart call for `BRK.B` also failed. I only noticed after checking the live responses and saving them as fixtures. Search now also tries the hyphen form, and the app still shows `BRK.B`.

## Skipped, and next

Search for stocks and crypto works. SQLite is in place, and I can create and list named watchlists. I have not finished watchlist delete, add/remove/reorder, watchlist detail with prices, OpenAPI export, the Expo screens, E1, E2, or the screen recording.

Next I would add delete, then items and reorder, then watchlist detail, including the case where one provider fails. After the app works I would add a short quote cache and measure E2.
