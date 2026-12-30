from fastapi import HTTPException

from app.models.asset import AssetType
from app.services.symbols import to_yahoo_symbol


def parse_asset_id(asset_id: str) -> tuple[AssetType, str]:
    if ":" not in asset_id:
        raise HTTPException(status_code=400, detail="Asset id must be '{type}:{provider_id}'")
    kind, provider_id = asset_id.split(":", 1)
    provider_id = provider_id.strip()
    if kind not in {AssetType.stock.value, AssetType.crypto.value} or not provider_id:
        raise HTTPException(status_code=400, detail="Asset id must be '{type}:{provider_id}'")
    asset_type = AssetType(kind)
    if asset_type == AssetType.stock:
        provider_id = to_yahoo_symbol(provider_id)
    return asset_type, provider_id
