
from collections import OrderedDict


class LRUCache:

    def __init__(self, max_size=100):
        if max_size <= 0:
            raise ValueError("Cache size must be greater than zero")

        self.max_size = max_size
        self.cache = OrderedDict()

        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.cache:
            self.misses += 1
            return None

        self.cache.move_to_end(key)
        self.hits += 1

        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)

    def clear(self):
        self.cache.clear()

    def stats(self):
        return {
            "hits": self.hits,
            "misses": self.misses,
            "size": len(self.cache)
        }
