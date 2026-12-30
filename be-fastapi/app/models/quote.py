from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DailyChangeBasis(str, Enum):
    previous_close = "previous_close"
    rolling_24h = "rolling_24h"


class Quote(BaseModel):
    # Fields with defaults are always sent, so mark them required in the schema.
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)

    latest_price: Optional[float] = Field(default=None, description="Missing when the provider has no price")
    previous_price: Optional[float] = Field(default=None, description="Missing when the previous price cannot be dated")
    daily_change_percent: Optional[float] = Field(
        default=None,
        description="(latest_price - previous_price) / previous_price * 100",
    )
    latest_dated: Optional[str] = Field(default=None, description="When latest_price was recorded (ISO 8601, UTC)")
    previous_dated: Optional[str] = Field(
        default=None,
        description=(
            "When previous_price applies (ISO 8601, UTC). For stocks this is the "
            "start of that trading session, as Yahoo dates its daily bars."
        ),
    )
    currency: Optional[str] = None
    daily_change_basis: DailyChangeBasis = Field(
        description="'previous_close' for stocks, 'rolling_24h' for crypto"
    )
    daily_change_definition: str = Field(description="Plain-language meaning of daily change for this asset")
