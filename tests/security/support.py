"""Explicit offline Redis boundary fixture, never a production fallback."""
from threading import Lock


class QuotaRedisFixture:
    def __init__(self):
        self.now = 1200
        self.counts = {}
        self.lock = Lock()

    def eval(self, script, numkeys, key, limit, window):
        with self.lock:
            bucket = (key, self.now // window)
            count = self.counts.get(bucket, 0)
            if count >= limit:
                return [0, window - self.now % window]
            self.counts[bucket] = count + 1
            return [1, window - self.now % window]
