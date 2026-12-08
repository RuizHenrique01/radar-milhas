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


class CapturingPublisher:
    def __init__(self, failing=False):
        self.published = []
        self.failing = failing

    def publish(self, groups):
        if self.failing:
            raise ConnectionError("s3 offline")
        self.published.append(groups)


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

    def use_case(self, feeds=("https://a",), failing=frozenset(), publisher=None):
        return MonitorPromotions(
            list(feeds), FakeSource(self.feed, failing), self.repository, self.notifier,
            page_publisher=publisher,
        )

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

    def test_without_publisher_page_is_not_published(self):
        self.assertFalse(self.use_case().execute().page_published)

    def test_page_lists_every_relevant_promotion_even_already_alerted(self):
        publisher = CapturingPublisher()
        self.use_case().execute()

        result = self.use_case(publisher=publisher).execute()

        self.assertTrue(result.page_published)
        self.assertEqual(result.new, 0)
        links = [p.link for _, items in publisher.published[0] for p in items]
        self.assertEqual(sorted(links), ["https://blog/1", "https://blog/3"])

    def test_page_is_refreshed_even_when_nothing_is_relevant(self):
        publisher = CapturingPublisher()
        self.feed["https://a"] = [promotion("Azul tem passagens a partir de 3.120 pontos", 9)]

        self.use_case(publisher=publisher).execute()

        self.assertEqual(publisher.published, [[]])

    def test_duplicated_link_appears_once_on_the_page(self):
        publisher = CapturingPublisher()
        self.feed["https://b"] = [promotion("Livelo dá 100% de bônus na transferência para LATAM Pass", 1)]

        self.use_case(feeds=("https://a", "https://b"), publisher=publisher).execute()

        links = [p.link for _, items in publisher.published[0] for p in items]
        self.assertEqual(links.count("https://blog/1"), 1)

    def test_page_failure_does_not_stop_the_alert(self):
        result = self.use_case(publisher=CapturingPublisher(failing=True)).execute()

        self.assertFalse(result.page_published)
        self.assertEqual(len(self.notifier.sent), 1)


if __name__ == "__main__":
    unittest.main()
