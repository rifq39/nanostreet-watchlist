from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class AssetType(str, Enum):
    stock = "stock"
    crypto = "crypto"


class Asset(BaseModel):
    id: str = Field(description="Stable identity: '{type}:{provider_id}'")
    type: AssetType
    symbol: str = Field(description="Display symbol, e.g. BRK.B")
    name: str
    provider_id: str = Field(description="Yahoo symbol or CoinGecko coin id")
    exchange: Optional[str] = None


def make_asset_id(asset_type: AssetType, provider_id: str) -> str:
    return f"{asset_type.value}:{provider_id}"
