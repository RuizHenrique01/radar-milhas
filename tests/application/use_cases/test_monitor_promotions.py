import unittest

from application.dtos.monitor_result import MonitorResult
from application.use_cases.monitor_promotions import MonitorPromotions
from domain.entities.promotion import Promotion


class FakeSource:
    def __init__(self, by_url, failing=frozenset()):
        self.by_url = by_url
        self.failing = failing

    def fetch(self, url):
        if url in self.failing:
            raise ConnectionError("offline")
        return self.by_url.get(url, [])


class FakeRepository:
    def __init__(self):
        self.seen = set()

    def register_if_new(self, link):
        if link in self.seen:
            return False
        self.seen.add(link)
        return True


class CapturingNotifier:
    def __init__(self):
        self.sent = []

    def send(self, groups):
        self.sent.append(groups)


def promotion(title, n):
    return Promotion(title, f"https://blog/{n}", "today", "https://feed")


class TestMonitorPromotions(unittest.TestCase):
    def setUp(self):
        self.feed = {
            "https://a": [
                promotion("Livelo dá 100% de bônus na transferência para LATAM Pass", 1),
                promotion("Azul tem passagens a partir de 3.120 pontos", 2),
                promotion("Uber volta a dar pontos Livelo em corridas", 3),
            ]
        }
        self.repository = FakeRepository()
        self.notifier = CapturingNotifier()

    def use_case(self, feeds=("https://a",), failing=frozenset()):
        return MonitorPromotions(list(feeds), FakeSource(self.feed, failing), self.repository, self.notifier)

    def test_returns_dto_with_counts(self):
        result = self.use_case().execute()

        self.assertIsInstance(result, MonitorResult)
        self.assertEqual((result.read, result.relevant, result.new), (3, 2, 2))
        self.assertEqual(result.by_category["transfer"], 1)

    def test_sends_groups_in_priority_order(self):
        self.use_case().execute()

        self.assertEqual([c.key for c, _ in self.notifier.sent[0]], ["transfer", "shopping"])

    def test_does_not_alert_twice(self):
        self.use_case().execute()
        result = self.use_case().execute()

        self.assertEqual(result.new, 0)
        self.assertEqual(len(self.notifier.sent), 1)

    def test_broken_feed_does_not_stop_the_others(self):
        result = self.use_case(feeds=("https://broken", "https://a"), failing={"https://broken"}).execute()

        self.assertEqual(result.new, 2)

    def test_nothing_new_sends_nothing(self):
        self.feed["https://a"] = [promotion("Azul tem passagens a partir de 3.120 pontos", 9)]
        self.use_case().execute()

        self.assertEqual(self.notifier.sent, [])


if __name__ == "__main__":
    unittest.main()
