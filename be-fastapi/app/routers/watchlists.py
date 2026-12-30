from fastapi import APIRouter, Depends, status

from app.deps import get_watchlist_service
from app.models.watchlist import Watchlist, WatchlistCreate
from app.services.watchlist_service import WatchlistService

router = APIRouter(tags=["watchlists"])


@router.post("/watchlists", response_model=Watchlist, status_code=status.HTTP_201_CREATED)
def create_watchlist(
    payload: WatchlistCreate,
    service: WatchlistService = Depends(get_watchlist_service),
) -> Watchlist:
    return service.create(payload)


@router.get("/watchlists", response_model=list[Watchlist])
def list_watchlists(
    service: WatchlistService = Depends(get_watchlist_service),
) -> list[Watchlist]:
    return service.list()


@router.delete("/watchlists/{watchlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist(
    watchlist_id: int,
    service: WatchlistService = Depends(get_watchlist_service),
) -> None:
    service.delete(watchlist_id)
