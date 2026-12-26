import asyncio
import random
import time
from typing import Optional


class RateLimiter:
    def __init__(self, max_per_second: float = 2):
        if max_per_second <= 0:
            max_per_second = 2
        self.max_per_second = max_per_second
        self.min_interval = 1.0 / max_per_second
        self.last_request: Optional[float] = None
        # 延迟到事件循环内创建 Lock，避免跨循环绑定问题
        self._lock: Optional[asyncio.Lock] = None

    def _get_lock(self) -> asyncio.Lock:
        if self._lock is None:
            self._lock = asyncio.Lock()
        return self._lock

    async def acquire(self):
        async with self._get_lock():
            current = time.monotonic()
            if self.last_request is not None:
                time_since_last = current - self.last_request
                if time_since_last < self.min_interval:
                    wait_time = self.min_interval - time_since_last
                    await asyncio.sleep(wait_time)

            # Jitter must run inside the lock so that the next caller waits
            # min_interval since the actual fire time, not since the prior
            # caller acquired the lock.
            await asyncio.sleep(random.uniform(0, 0.5))
            self.last_request = time.monotonic()
