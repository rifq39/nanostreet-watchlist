import re

CLASS_SHARE = re.compile(r"^([A-Z]{1,5})-([A-Z])$")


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
    return symbol.strip().upper().replace(".", "-")


def to_display_symbol(yahoo_symbol: str) -> str:
    symbol = yahoo_symbol.strip().upper()
    match = CLASS_SHARE.match(symbol)
    if match:
        return f"{match.group(1)}.{match.group(2)}"
    return symbol
