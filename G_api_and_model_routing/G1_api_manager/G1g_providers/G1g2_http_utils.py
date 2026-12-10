"""One place that talks HTTP and turns responses into the error taxonomy."""
import requests

from ..G1a_errors import (AuthError, BadRequest, ProviderTimeout, ProviderUnavailable,
                        QuotaExhausted, RateLimited)

QUOTA_WORDS = ("insufficient_quota", "quota", "billing", "credit", "exceeded your current", "balance")


def parse_retry_after(headers):
    value = (headers or {}).get("retry-after") or (headers or {}).get("Retry-After")
    try:
        return float(value) if value is not None else None
    except ValueError:
        return None


def remaining_meta(headers):
    h = {k.lower(): v for k, v in (headers or {}).items()}
    for name in ("x-ratelimit-remaining-requests", "x-ratelimit-remaining", "anthropic-ratelimit-requests-remaining"):
        if name in h:
            return {"remaining": h[name]}
    return {}


def classify(status, headers, text):
    body = (text or "")[:300].lower()
    retry_after = parse_retry_after(headers)
    msg = f"HTTP {status}: {body[:160]}"
    if status in (401, 403):
        return AuthError(msg, status=status)
    if status == 402:
        return QuotaExhausted(msg, status=status)
    if status == 429:
        if any(w in body for w in QUOTA_WORDS):
            return QuotaExhausted(msg, status=status, retry_after=retry_after)
        return RateLimited(msg, status=status, retry_after=retry_after)
    if status in (408, 504):
        return ProviderTimeout(msg, status=status, retry_after=retry_after)
    if status >= 500:
        return ProviderUnavailable(msg, status=status, retry_after=retry_after)
    return BadRequest(msg, status=status)


def request(method, url, *, headers=None, json=None, data=None, files=None, params=None, timeout=30):
    """Returns the requests.Response for 2xx, otherwise raises a classified ApiError."""
    try:
        resp = requests.request(method, url, headers=headers, json=json, data=data, files=files,
                                params=params, timeout=timeout)
    except requests.Timeout as err:
        raise ProviderTimeout("request timed out") from err
    except requests.ConnectionError as err:
        raise ProviderUnavailable("connection failed") from err
    except requests.RequestException as err:
        raise ProviderUnavailable(type(err).__name__) from err
    if resp.status_code >= 300:
        raise classify(resp.status_code, resp.headers, resp.text)
    return resp
