from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AssetType(str, Enum):
    stock = "stock"
    crypto = "crypto"


class Asset(BaseModel):
    # Fields with defaults are always sent, so mark them required in the schema.
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)

    id: str = Field(description="Stable identity: '{type}:{provider_id}'")
    type: AssetType
    symbol: str = Field(description="Display symbol, e.g. BRK.B")
    name: str
    provider_id: str = Field(description="Yahoo symbol or CoinGecko coin id")
    exchange: Optional[str] = None
