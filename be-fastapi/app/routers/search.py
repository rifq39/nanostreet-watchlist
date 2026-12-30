from fastapi import APIRouter, Depends, Query

from app.constants import DEFAULT_NEWS_COUNT, DEFAULT_QUOTES_COUNT
from app.deps import get_search_service
from app.models.search import SearchResponse
from app.services.search_service import SearchService

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchResponse)
def search_assets(
    q: str = Query(..., min_length=1, description="Symbol or name"),
    quotes_count: int = Query(DEFAULT_QUOTES_COUNT, ge=1, le=50, description="Yahoo quotesCount"),
    news_count: int = Query(DEFAULT_NEWS_COUNT, ge=0, le=20, description="Yahoo newsCount"),
    service: SearchService = Depends(get_search_service),
) -> SearchResponse:
    return service.search(q, quotes_count=quotes_count, news_count=news_count)
