import unittest
from unittest import mock

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.local.in_memory import ConsoleNotifier, InMemoryRepository


class TestInMemoryRepository(unittest.TestCase):
    def test_registers_only_once(self):
        repository = InMemoryRepository()

        self.assertTrue(repository.register_if_new("https://x/1"))
        self.assertFalse(repository.register_if_new("https://x/1"))


class TestConsoleNotifier(unittest.TestCase):
    def test_prints_and_keeps_sent_groups(self):
        notifier = ConsoleNotifier()
        groups = [(CATEGORIES[0], [Promotion("Livelo 100% bônus", "https://x/1", "today", "f")])]

        with mock.patch("builtins.print") as printed:
            notifier.send(groups)

        self.assertEqual(notifier.sent, [groups])
        self.assertTrue(printed.called)


if __name__ == "__main__":
    unittest.main()
