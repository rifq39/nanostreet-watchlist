import threading
from collections import Counter
from typing import Any, Optional

import httpx

from app.config import settings


class UpstreamError(Exception):
    def __init__(
        self, provider: str, message: str, status_code: Optional[int] = None, unreachable: bool = False
    ):
        super().__init__(message)
        self.provider = provider
        self.message = message
        self.status_code = status_code
        self.unreachable = unreachable

    @property
    def overloaded(self) -> bool:
        """More requests to this provider right now would likely fail too."""
        return self.unreachable or self.status_code == 429


# Upstream requests sent per provider, read by `make measure`.
request_counts: Counter = Counter()
_count_lock = threading.Lock()


def get_json(
    provider: str, url: str, params: Optional[dict[str, Any]] = None, expect: type = dict
) -> Any:
    with _count_lock:
        request_counts[provider] += 1
    try:
        response = httpx.get(
            url,
            params=params,
            headers={"User-Agent": settings.http_user_agent, "Accept": "application/json"},
            timeout=settings.http_timeout_seconds,
        )
    except httpx.TimeoutException as exc:
        raise UpstreamError(provider, f"{provider} timed out", unreachable=True) from exc
    except (httpx.HTTPError, httpx.InvalidURL) as exc:
        raise UpstreamError(provider, f"{provider} request failed: {exc}", unreachable=True) from exc

    if response.status_code >= 400:
        raise UpstreamError(
            provider,
            f"{provider} returned HTTP {response.status_code}",
            status_code=response.status_code,
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise UpstreamError(provider, f"{provider} returned invalid JSON") from exc

    # Most endpoints we call answer with a JSON object.
    if not isinstance(payload, expect):
        raise unexpected_data(provider)
    return payload


def unexpected_data(provider: str) -> UpstreamError:
    return UpstreamError(provider, f"{provider} returned unexpected data")


def expect_dict(provider: str, value: Any) -> dict[str, Any]:
    """Missing means empty. Any other wrong shape is a provider failure."""
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise unexpected_data(provider)
    return value


def expect_list(provider: str, value: Any) -> list[Any]:
    """Missing means empty. Any other wrong shape is a provider failure."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise unexpected_data(provider)
    return value
