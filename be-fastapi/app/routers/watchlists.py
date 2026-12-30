from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.constants import DEFAULT_VS_CURRENCY, MAX_PAGE_SIZE
from app.deps import get_watchlist_detail_service, get_watchlist_service
from app.models.watchlist import (
    Watchlist,
    WatchlistCreate,
    WatchlistDetail,
    WatchlistItem,
    WatchlistItemCreate,
    WatchlistItemsOrder,
    WatchlistSort,
    WatchlistSummary,
    WatchlistUpdate,
)
from app.routers.pagination import PageParams, page_params
from app.services.watchlist_detail_service import WatchlistDetailService
from app.services.watchlist_service import WatchlistService

router = APIRouter(tags=["watchlists"])


@router.post("/watchlists", response_model=Watchlist, status_code=status.HTTP_201_CREATED)
def create_watchlist(
    payload: WatchlistCreate,
    service: WatchlistService = Depends(get_watchlist_service),
) -> Watchlist:
    return service.create(payload)


@router.get("/watchlists", response_model=list[WatchlistSummary])
def list_watchlists(
    limit: Optional[int] = Query(None, ge=1, le=MAX_PAGE_SIZE, description="Page size. Omit to get every watchlist"),
    before_id: Optional[int] = Query(None, description="Return watchlists older than this id"),
    service: WatchlistService = Depends(get_watchlist_service),
) -> list[WatchlistSummary]:
    """Watchlists, newest first."""
    return service.list(limit=limit, before_id=before_id)


@router.get("/watchlists/{watchlist_id}", response_model=WatchlistDetail)
def get_watchlist(
    watchlist_id: int,
    vs_currency: str = Query(DEFAULT_VS_CURRENCY, min_length=1, description="Currency for crypto prices"),
    sort: WatchlistSort = Query(
        WatchlistSort.saved,
        description="'daily_change' puts the highest first and missing values last. The saved order is untouched",
    ),
    page: PageParams = Depends(page_params),
    service: WatchlistDetailService = Depends(get_watchlist_detail_service),
) -> WatchlistDetail:
    return service.get_detail(
        watchlist_id, vs_currency=vs_currency, limit=page.limit, offset=page.offset, sort=sort
    )


@router.patch("/watchlists/{watchlist_id}", response_model=Watchlist)
def update_watchlist(
    watchlist_id: int,
    payload: WatchlistUpdate,
    service: WatchlistService = Depends(get_watchlist_service),
) -> Watchlist:
    return service.update(watchlist_id, payload)


@router.delete("/watchlists/{watchlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist(
    watchlist_id: int,
    service: WatchlistService = Depends(get_watchlist_service),
) -> None:
    service.delete(watchlist_id)


@router.post(
    "/watchlists/{watchlist_id}/items",
    response_model=WatchlistItem,
    status_code=status.HTTP_201_CREATED,
)
def add_watchlist_item(
    watchlist_id: int,
    payload: WatchlistItemCreate,
    service: WatchlistService = Depends(get_watchlist_service),
) -> WatchlistItem:
    return service.add_item(watchlist_id, payload)


@router.get("/watchlists/{watchlist_id}/items", response_model=list[WatchlistItem])
def list_watchlist_items(
    watchlist_id: int,
    page: PageParams = Depends(page_params),
    service: WatchlistService = Depends(get_watchlist_service),
) -> list[WatchlistItem]:
    return service.list_items(watchlist_id, limit=page.limit, offset=page.offset)


@router.put("/watchlists/{watchlist_id}/items/order", response_model=list[WatchlistItem])
def reorder_watchlist_items(
    watchlist_id: int,
    payload: WatchlistItemsOrder,
    service: WatchlistService = Depends(get_watchlist_service),
) -> list[WatchlistItem]:
    return service.reorder_items(watchlist_id, payload)


@router.delete(
    "/watchlists/{watchlist_id}/items/{asset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_watchlist_item(
    watchlist_id: int,
    asset_id: str,
    service: WatchlistService = Depends(get_watchlist_service),
) -> None:
    service.remove_item(watchlist_id, asset_id)
