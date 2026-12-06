import unittest

from domain.value_objects.category import Category, normalize


class TestNormalize(unittest.TestCase):
    def test_strips_accents_and_lowercases(self):
        self.assertEqual(normalize("Bônus TRANSFERÊNCIA"), "bonus transferencia")


class TestCategory(unittest.TestCase):
    def setUp(self):
        self.category = Category(
            key="test",
            title="Test",
            rules=((("livelo",), ("bônus", "desconto")), (("hotel",), ("gramado",))),
        )

    def test_matches_when_every_group_has_a_term(self):
        self.assertTrue(self.category.matches(normalize("Livelo com bônus")))

    def test_does_not_match_when_a_group_is_missing(self):
        self.assertFalse(self.category.matches(normalize("Livelo hoje")))

    def test_any_rule_is_enough(self):
        self.assertTrue(self.category.matches(normalize("Hotel em Gramado")))


if __name__ == "__main__":
    unittest.main()
