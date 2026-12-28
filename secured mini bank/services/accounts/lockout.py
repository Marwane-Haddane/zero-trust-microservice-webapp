"""Bounded, process-local protection for the internal service endpoint."""
from collections import OrderedDict
from threading import Lock
from time import monotonic


class AttemptGuard:
    def __init__(self, limit=5, window=300, capacity=4096, clock=monotonic):
        self.limit, self.window, self.capacity, self.clock = limit, window, capacity, clock
        self.entries = OrderedDict()
        self.lock = Lock()

    def blocked(self, source):
        with self.lock:
            now = self.clock()
            entry = self.entries.get(source)
            if entry and entry[1] <= now:
                del self.entries[source]
                return False
            return bool(entry and entry[0] >= self.limit)

    def failed(self, source):
        with self.lock:
            now = self.clock()
            count, expires = self.entries.pop(source, (0, now + self.window))
            if expires <= now:
                count, expires = 0, now + self.window
            self.entries[source] = (count + 1, expires)
            while len(self.entries) > self.capacity:
                self.entries.popitem(last=False)
            return count + 1 >= self.limit

    def succeeded(self, source):
        with self.lock:
            self.entries.pop(source, None)
