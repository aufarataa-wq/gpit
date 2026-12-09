import unittest

from gpit.runtime_memory import IdleSessionCache, KVSessionCache


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class IdleSessionCacheTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.cache = IdleSessionCache(ttl_seconds=1.0, max_entries=2, clock=self.clock)

    def test_default_ttl_is_one_second(self):
        self.assertEqual(IdleSessionCache().ttl_seconds, 1.0)

    def test_entry_expires_after_one_second_of_idle_time(self):
        self.cache.put("session-a", {"history": "small"})
        self.assertEqual(self.cache.get("session-a"), {"history": "small"})
        self.clock.advance(0.999)
        self.assertEqual(self.cache.get("session-a"), {"history": "small"})
        self.clock.advance(0.001)
        self.assertIsNone(self.cache.get("session-a"))

    def test_put_refreshes_expiration(self):
        self.cache.put("session-a", "state")
        self.clock.advance(0.8)
        self.cache.put("session-a", "refreshed")
        self.clock.advance(0.8)
        self.assertEqual(self.cache.get("session-a"), "refreshed")

    def test_lru_bound_prevents_unbounded_session_growth(self):
        self.cache.put("a", 1)
        self.cache.put("b", 2)
        self.cache.get("a")
        self.cache.put("c", 3)
        self.assertIsNone(self.cache.get("b"))
        self.assertEqual(self.cache.get("a"), 1)
        self.assertEqual(self.cache.get("c"), 3)

    def test_delete_and_clear(self):
        self.cache.put("a", 1)
        self.assertTrue(self.cache.delete("a"))
        self.assertFalse(self.cache.delete("a"))
        self.cache.put("b", 2)
        self.assertEqual(self.cache.clear(), 1)
        self.assertEqual(self.cache.stats()["entries"], 0)

    def test_invalid_configuration_is_rejected(self):
        with self.assertRaises(ValueError):
            IdleSessionCache(ttl_seconds=0)
        with self.assertRaises(ValueError):
            IdleSessionCache(max_entries=0)


class KVSessionCacheTests(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.cache = KVSessionCache(ttl_seconds=1.0, max_entries=2,
                                    max_tokens=8, clock=self.clock)

    def test_kv_entry_expires_after_one_second(self):
        marker = object()
        self.cache.put("a", [1, 2, 3], marker)
        self.clock.advance(0.999)
        self.assertEqual(self.cache.stats()["entries"], 1)
        self.clock.advance(0.001)
        self.assertEqual(self.cache.purge_expired(), 1)
        self.assertEqual(self.cache.stats()["entries"], 0)

    def test_take_only_reuses_an_exact_cached_prefix(self):
        marker = object()
        self.cache.put("a", [1, 2, 3], marker)
        prefix, value = self.cache.take("a", [1, 2, 3, 4])
        self.assertEqual(prefix, (1, 2, 3))
        self.assertIs(value, marker)
        self.assertEqual(self.cache.stats()["entries"], 0)

    def test_mismatched_prefix_is_discarded(self):
        self.cache.put("a", [1, 2, 3], object())
        self.assertIsNone(self.cache.take("a", [1, 9, 3, 4]))
        self.assertEqual(self.cache.stats()["entries"], 0)

    def test_token_budget_evicts_oldest_entry(self):
        self.cache.put("a", [1, 2, 3, 4, 5], object())
        self.cache.put("b", [1, 2, 3, 4, 5, 6], object())
        stats = self.cache.stats()
        self.assertLessEqual(stats["cached_prefix_tokens"], 8)
        self.assertEqual(stats["entries"], 1)

    def test_inactive_cache_can_be_deleted(self):
        self.cache.put("a", [1, 2], object())
        self.assertTrue(self.cache.delete("a"))
        self.assertEqual(self.cache.stats()["entries"], 0)


if __name__ == "__main__":
    unittest.main()
