from pydantic import BaseModel, Field


class WatchlistCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)


class WatchlistUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)


class Watchlist(BaseModel):
    id: int
    name: str
    created_at: str
    updated_at: str
