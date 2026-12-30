import re
from pathlib import Path

# Time
DAY_SECONDS = 24 * 60 * 60
HOUR_MS = 60 * 60 * 1000
DAY_MS = 24 * HOUR_MS
# A crypto point further than this from the 24h mark is not a fair "daily" comparison.
CRYPTO_TOLERANCE_MS = 2 * HOUR_MS

# Daily change
STOCK_DEFINITION = (
    "Change from the close of the previous trading session to the latest regular-session price."
)
CRYPTO_DEFINITION = "Change from the price about 24 hours before the latest price."

# Storage
MIGRATIONS_DIR = Path(__file__).resolve().parents[1] / "migrations"

# Watchlists
WATCHLIST_NAME_MAX_LENGTH = 80
MAX_PARALLEL_QUOTES = 8

# Stocks
STOCK_QUOTE_TYPES = {"EQUITY", "ETF"}
# We never read Yahoo's lists, so turning them off changes the URL but not the quotes.
YAHOO_SEARCH_RETRY_PARAMS = {"listsCount": 0}
# US class shares only (BRK.B, BF.A). Other suffixes such as .L or .TO are
# Yahoo exchange codes and must keep their dot.
CLASS_SHARE = re.compile(r"^([A-Z]{1,5})[.-]([ABC])$")

# Defaults for provider query params
DEFAULT_QUOTES_COUNT = 10
DEFAULT_NEWS_COUNT = 0
DEFAULT_INTERVAL = "1d"
DEFAULT_RANGE = "5d"
DEFAULT_VS_CURRENCY = "usd"
DEFAULT_DAYS = 2

# Pagination
MAX_PAGE_SIZE = 100
# Keeps offsets inside SQLite's integer range.
MAX_OFFSET = 1_000_000

# Upstream load
YAHOO_BATCH_SIZE = 20  # Yahoo's spark endpoint rejects more than 20 symbols.
COINGECKO_BATCH_SIZE = 250  # Largest page /coins/markets allows.
CACHE_MAX_ENTRIES = 1000
