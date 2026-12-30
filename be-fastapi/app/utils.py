from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import HTTPException

from app.constants import CLASS_SHARE
from app.models.asset import AssetType


# Time and numbers
def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def iso_from_unix(timestamp: Optional[float], millis: bool = False) -> Optional[str]:
    if timestamp is None:
        return None
    seconds = timestamp / 1000 if millis else timestamp
    return datetime.fromtimestamp(seconds, tz=timezone.utc).isoformat()


def percent_change(latest: Optional[float], previous: Optional[float]) -> Optional[float]:
    if latest is None or previous is None or previous == 0:
        return None
    return (latest - previous) / previous * 100


def as_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


# Stock symbols
def yahoo_query_variants(query: str) -> list[str]:
    raw = query.strip()
    variants = [raw]
    dotted = raw.replace(".", "-")
    if dotted != raw:
        variants.append(dotted)
    hyphenated = raw.replace("-", ".")
    if hyphenated != raw:
        variants.append(hyphenated)
    # Preserve order, drop duplicates.
    seen: set[str] = set()
    unique: list[str] = []
    for item in variants:
        key = item.upper()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def to_yahoo_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    match = CLASS_SHARE.match(symbol)
    if match:
        return f"{match.group(1)}-{match.group(2)}"
    return symbol


def to_display_symbol(yahoo_symbol: str) -> str:
    symbol = yahoo_symbol.strip().upper()
    match = CLASS_SHARE.match(symbol)
    if match:
        return f"{match.group(1)}.{match.group(2)}"
    return symbol


# Asset ids
def make_asset_id(asset_type: AssetType, provider_id: str) -> str:
    return f"{asset_type.value}:{provider_id}"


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
