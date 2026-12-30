from typing import Any, Optional

import httpx

from app.config import settings


class UpstreamError(Exception):
    def __init__(self, provider: str, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.provider = provider
        self.message = message
        self.status_code = status_code


def get_json(provider: str, url: str, params: Optional[dict[str, Any]] = None) -> Any:
    try:
        response = httpx.get(
            url,
            params=params,
            headers={"User-Agent": settings.http_user_agent, "Accept": "application/json"},
            timeout=settings.http_timeout_seconds,
        )
    except httpx.TimeoutException as exc:
        raise UpstreamError(provider, f"{provider} timed out") from exc
    except (httpx.HTTPError, httpx.InvalidURL) as exc:
        raise UpstreamError(provider, f"{provider} request failed: {exc}") from exc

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

    # Every endpoint we call answers with a JSON object.
    if not isinstance(payload, dict):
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
