import random


def backoff_delay(attempt, base=0.5, cap=30.0, jitter=0.25, retry_after=None, rng=random.random):
    """Exponential backoff with jitter. `attempt` starts at 0. A provider's Retry-After wins."""
    if retry_after is not None:
        return min(float(retry_after), cap)
    delay = min(cap, base * (2 ** attempt))
    return delay * (1 + jitter * (2 * rng() - 1))
