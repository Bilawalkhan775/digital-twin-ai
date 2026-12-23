"""Thread-safe, process-local sliding-window request quota."""

from collections import defaultdict, deque
from math import ceil
from threading import Lock
from time import monotonic


class SlidingWindowLimiter:
    """Limit accepted requests per client and globally.

    Only accepted requests are stored. The global limit therefore bounds
    both the event queue and the number of tracked client identities.
    A reverse proxy/shared limiter is still required for multi-worker quotas.
    """

    def __init__(self, per_client, global_limit, window_seconds=60, clock=monotonic):
        if not 0 < per_client <= global_limit or window_seconds <= 0:
            raise ValueError("Invalid rate-limit configuration.")
        self.per_client = per_client
        self.global_limit = global_limit
        self.window = window_seconds
        self.clock = clock
        self._events = deque()
        self._clients = defaultdict(deque)
        self._lock = Lock()

    def retry_after(self, client):
        """Record an accepted request, or return retry seconds if rejected."""
        with self._lock:
            now = self.clock()
            while self._events and now - self._events[0][0] >= self.window:
                _, expired_client = self._events.popleft()
                queue = self._clients[expired_client]
                queue.popleft()
                if not queue:
                    del self._clients[expired_client]

            queue = self._clients.get(client)
            waits = []
            if len(self._events) >= self.global_limit:
                waits.append(self.window - (now - self._events[0][0]))
            if queue and len(queue) >= self.per_client:
                waits.append(self.window - (now - queue[0]))
            if waits:
                return max(1, ceil(max(waits)))

            self._events.append((now, client))
            self._clients[client].append(now)
            return None
