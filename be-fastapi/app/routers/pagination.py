from dataclasses import dataclass
from typing import Optional

from fastapi import Query

from app.constants import MAX_OFFSET, MAX_PAGE_SIZE


@dataclass
class PageParams:
    limit: Optional[int]
    offset: int


def page_params(
    limit: Optional[int] = Query(None, ge=1, le=MAX_PAGE_SIZE, description="Page size. Omit to get every result"),
    offset: int = Query(0, ge=0, le=MAX_OFFSET, description="Number of results to skip"),
) -> PageParams:
    return PageParams(limit=limit, offset=offset)
