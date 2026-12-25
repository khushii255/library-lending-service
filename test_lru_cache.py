
from lru_cache import LRUCache


def test_cache_stores_and_retrieves_values():
    cache = LRUCache(max_size=3)

    cache.put("python", ["Python Book"])

    assert cache.get("python") == ["Python Book"]


def test_cache_tracks_hits_and_misses():
    cache = LRUCache(max_size=3)

    cache.put("java", ["Java Book"])

    cache.get("java")
    cache.get("python")

    stats = cache.stats()

    assert stats["hits"] == 1
    assert stats["misses"] == 1


def test_cache_removes_least_recently_used_item():
    cache = LRUCache(max_size=2)

    cache.put("java", ["Java Book"])
    cache.put("python", ["Python Book"])

    # Make Java recently used
    cache.get("java")

    # This should remove Python
    cache.put("sql", ["SQL Book"])

    assert cache.get("java") == ["Java Book"]
    assert cache.get("python") is None
    assert cache.get("sql") == ["SQL Book"]


def test_cache_clear():
    cache = LRUCache(max_size=3)

    cache.put("java", ["Java Book"])
    cache.clear()

    assert cache.get("java") is None
    assert cache.stats()["size"] == 0


def test_cache_rejects_invalid_size():
    import pytest

    with pytest.raises(ValueError):
        LRUCache(max_size=0)
