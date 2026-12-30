import math
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import HTTPException

from app.constants import CLASS_SHARE, DAY_SECONDS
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
    return as_float((latest - previous) / previous * 100)


def as_float(value: Any) -> Optional[float]:
    # float(False) is 0.0 and float("nan") parses, so both are rejected here.
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def as_price(value: Any) -> Optional[float]:
    # Stocks and coins do not trade at 0, so 0 or less is treated as missing.
    price = as_float(value)
    return price if price is not None and price > 0 else None


def as_timestamp(value: Any, millis: bool = False) -> Optional[float]:
    timestamp = as_float(value)
    if timestamp is None or timestamp <= 0:
        return None
    try:
        # Leave a day of room so shifting into the exchange timezone stays valid.
        seconds = timestamp / 1000 if millis else timestamp
        datetime.fromtimestamp(seconds + DAY_SECONDS, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None
    return timestamp


def as_text(value: Any) -> Optional[str]:
    return value if isinstance(value, str) and value else None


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


# Pagination
def paginate(rows: list, limit: Optional[int], offset: int = 0) -> tuple[list, Optional[int]]:
    """Return one page of rows and the offset of the next page, if there is one."""
    if limit is None:
        return rows[offset:], None
    end = offset + limit
    return rows[offset:end], end if end < len(rows) else None


def iso_to_unix(value: Any) -> Optional[float]:
    text = as_text(value)
    if text is None:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return as_timestamp(parsed.timestamp())
    except (ValueError, OverflowError, OSError):
        return None


def chunks(rows: list, size: int) -> list[list]:
    return [rows[start : start + size] for start in range(0, len(rows), size)]
