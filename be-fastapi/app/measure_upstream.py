"""Count upstream requests for a watchlist of 20 stocks and 10 coins. Run `make measure`."""

import tempfile
from pathlib import Path

from app.config import settings
from app.deps import get_watchlist_detail_service, get_watchlist_repository
from app.models.asset import Asset
from app.repositories.http import request_counts
from app.repositories.sqlite import init_db
from app.utils import make_asset_id, parse_asset_id

STOCKS = "AAPL MSFT NVDA GOOGL AMZN META TSLA NFLX AMD INTC ORCL IBM CSCO ADBE CRM QCOM TXN AVGO UBER BRK-B".split()
COINS = "bitcoin ethereum tether ripple binancecoin solana dogecoin cardano tron chainlink".split()


def _open(service, watchlist_id: int, label: str) -> None:
    request_counts.clear()
    items = service.get_detail(watchlist_id).items
    priced = sum(item.latest_price is not None for item in items)
    print(
        f"{label}: {sum(request_counts.values())} requests "
        f"(yahoo {request_counts['yahoo']}, coingecko {request_counts['coingecko']}), "
        f"{priced}/{len(items)} items priced"
    )
    for reason in sorted({item.error.message for item in items if item.error}):
        print(f"  error: {reason}")


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        settings.database_path = str(Path(folder) / "measure.db")
        init_db()
        repository = get_watchlist_repository()
        watchlist_id = repository.create("Measure").id
        for raw in [f"stock:{s}" for s in STOCKS] + [f"crypto:{c}" for c in COINS]:
            kind, provider_id = parse_asset_id(raw)
            repository.add_item(
                watchlist_id,
                Asset(id=make_asset_id(kind, provider_id), type=kind, symbol=provider_id, name=provider_id, provider_id=provider_id),
            )
        service = get_watchlist_detail_service()
        _open(service, watchlist_id, "First open")
        _open(service, watchlist_id, "Second open")


if __name__ == "__main__":
    main()
