import re

# US class shares only (BRK.B, BF.A). Other suffixes such as .L or .TO are
# Yahoo exchange codes and must keep their dot.
CLASS_SHARE = re.compile(r"^([A-Z]{1,5})[.-]([ABC])$")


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
