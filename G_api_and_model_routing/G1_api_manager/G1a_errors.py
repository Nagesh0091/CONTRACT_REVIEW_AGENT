"""Error taxonomy. Providers translate their own failures into these classes so the
manager can decide what to do: rotate the key, retry, or fail over to another provider."""


class ApiError(Exception):
    retry_after = None          # seconds, when the provider says how long to wait
    status = None

    def __init__(self, message="", *, retry_after=None, status=None):
        super().__init__(message)
        if retry_after is not None:
            self.retry_after = retry_after
        if status is not None:
            self.status = status


class AuthError(ApiError):
    """Key is invalid, revoked or not authorised  ->  mark key invalid, rotate."""


class QuotaExhausted(ApiError):
    """Key ran out of quota or credit  ->  park key until quota resets, rotate."""


class RateLimited(ApiError):
    """Too many requests right now  ->  short cooldown for the key, rotate."""


class ProviderTimeout(ApiError):
    """No answer in time  ->  retry with backoff, then fail over."""


class ProviderUnavailable(ApiError):
    """5xx or connection failure  ->  retry with backoff, then fail over."""


class BadRequest(ApiError):
    """The request itself was refused (too long, malformed). Not the key's fault."""


class NoProviderAvailable(ApiError):
    """Every compatible provider/key is down, parked or exhausted right now."""

    def __init__(self, message="", *, retry_after=None, pool=None, details=None):
        super().__init__(message, retry_after=retry_after)
        self.pool, self.details = pool, details or []
