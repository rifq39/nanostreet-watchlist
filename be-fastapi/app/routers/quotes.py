from fastapi import APIRouter, Depends, Query

from app.deps import get_quote_service
from app.models.quote import QuoteResponse
from app.services.quote_service import QuoteService

router = APIRouter(tags=["quotes"])


@router.get("/quotes/{asset_id}", response_model=QuoteResponse)
def get_quote(
    asset_id: str,
    vs_currency: str = Query("usd", min_length=1, description="CoinGecko vs_currency"),
    days: int = Query(2, ge=1, le=365, description="CoinGecko market_chart days"),
    interval: str = Query("1d", min_length=1, description="Yahoo chart interval"),
    range_: str = Query("5d", alias="range", min_length=1, description="Yahoo chart range"),
    service: QuoteService = Depends(get_quote_service),
) -> QuoteResponse:
    return service.get_quote(
        asset_id,
        vs_currency=vs_currency,
        days=days,
        interval=interval,
        range_=range_,
    )
