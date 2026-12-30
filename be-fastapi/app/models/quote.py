from typing import Optional

from pydantic import BaseModel, Field

from app.models.asset import AssetType


class QuoteResponse(BaseModel):
    id: str
    type: AssetType
    provider_id: str
    latest_price: Optional[float] = Field(default=None, description="Missing when the provider has no price")
    previous_price: Optional[float] = Field(default=None, description="Missing when the previous price cannot be dated")
    daily_change_percent: Optional[float] = None
    latest_dated: Optional[str] = None
    previous_dated: Optional[str] = None
    currency: Optional[str] = None
