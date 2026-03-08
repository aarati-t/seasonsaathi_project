import time
from typing import Callable, TypeVar

T = TypeVar('T')


def retry_with_backoff(fn: Callable[[], T], attempts: int = 3, delays: tuple[float, ...] = (0.1, 0.2, 0.4)) -> T:
    last_exc = None
    for idx in range(attempts):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if idx < attempts - 1:
                time.sleep(delays[min(idx, len(delays) - 1)])
    raise last_exc
