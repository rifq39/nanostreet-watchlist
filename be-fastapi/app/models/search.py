from typing import List

from pydantic import BaseModel

from app.models.asset import Asset
from app.models.pagination import PageInfo


class ProviderError(BaseModel):
    provider: str
    message: str


class SearchResponse(PageInfo):
    query: str
    results: List[Asset]
    provider_errors: List[ProviderError] = []
