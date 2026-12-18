"""Bounded retries for transient provider failures."""

import random
import time
from collections.abc import Callable

from modules.ai_generator import AIProviderError


def is_transient(error: AIProviderError) -> bool:
    return getattr(error.__cause__, "status_code", None) in {429, 500, 502, 503, 504}


def generate_with_retry(operation: Callable[[], str], attempts: int = 3) -> str:
    """Retry transient upstream errors without changing providers."""
    if attempts < 1:
        raise ValueError("attempts must be positive")
    for attempt in range(attempts):
        try:
            return operation()
        except AIProviderError as exc:
            cause = exc.__cause__
            if not is_transient(exc) or attempt + 1 == attempts:
                raise
            response = getattr(cause, "response", None)
            headers = getattr(response, "headers", {}) or {}
            try:
                delay = float(headers.get("retry-after", 0))
            except (TypeError, ValueError):
                delay = 0
            if delay > 10:
                raise
            time.sleep(max(delay, min(2 ** attempt + random.uniform(0, 0.5), 10)))
    raise RuntimeError("Unreachable retry state")
