from typing import List

from pydantic import BaseModel

from app.models.asset import Asset


class ProviderError(BaseModel):
    provider: str
    message: str


class SearchResponse(BaseModel):
    query: str
    results: List[Asset]
    provider_errors: List[ProviderError] = []
