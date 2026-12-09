import unittest

from gpit.runtime_memory import IdleSessionCache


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


if __name__ == "__main__":
    unittest.main()
