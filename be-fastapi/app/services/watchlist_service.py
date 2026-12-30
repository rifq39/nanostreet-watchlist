from fastapi import HTTPException

from app.models.watchlist import Watchlist, WatchlistCreate
from app.repositories.watchlists import WatchlistRepository


class WatchlistService:
    def __init__(self, repository: WatchlistRepository):
        self.repository = repository

    def create(self, payload: WatchlistCreate) -> Watchlist:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=422, detail="Watchlist name is required")
        return self.repository.create(name)

    def list(self) -> list[Watchlist]:
        return self.repository.list()

    def delete(self, watchlist_id: int) -> None:
        deleted = self.repository.delete(watchlist_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Watchlist not found")
