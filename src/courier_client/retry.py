"""Retry rules and exponential backoff for courier API requests."""

import random
import time
from collections.abc import Callable, Mapping

MAX_ATTEMPTS = 3
RETRYABLE_STATUS_CODES = {429, 502, 503, 504}
RETRYABLE_METHODS = {"GET", "PUT", "DELETE"}

BASE_DELAYS = {
    1: 0.5,
    2: 1.0,
}


def is_retryable_request(
    method: str,
    headers: Mapping[str, str] | None = None,
) -> bool:
    """Check whether repeating this HTTP request is safe."""

    method = method.upper()

    if method in RETRYABLE_METHODS:
        return True

    if method == "POST" and headers:
        return any(
            key.lower() == "idempotency-key" and bool(value)
            for key, value in headers.items()
        )

    return False


def is_retryable_status(status_code: int) -> bool:
    """Check whether an HTTP response status should be retried."""

    return status_code in RETRYABLE_STATUS_CODES


def wait_before_retry(
    attempt: int,
    retry_after: int | None = None,
    sleep_func: Callable[[float], None] = time.sleep,
    random_func: Callable[[float, float], float] = random.uniform,
) -> float:
    """Wait using exponential backoff and up to 20% jitter."""

    if retry_after is not None:
        delay = float(retry_after)
    else:
        base_delay = BASE_DELAYS[attempt]
        jitter_multiplier = random_func(0.8, 1.2)
        delay = base_delay * jitter_multiplier

    sleep_func(delay)
    return delay
