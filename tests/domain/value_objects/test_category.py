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

    def test_term_must_start_a_word(self):
        category = Category(key="t", title="T", rules=((("uber",),),))
        self.assertTrue(category.matches(normalize("Pontos Livelo na Uber")))
        self.assertFalse(category.matches(normalize("Hotéis em Uberlândia")))

    def test_excludes_block_the_match(self):
        category = Category(key="t", title="T", rules=((("livelo",), ("bonus",)),), excludes=("smiles",))
        self.assertTrue(category.matches(normalize("Livelo com bônus")))
        self.assertFalse(category.matches(normalize("Livelo dá bônus para Smiles")))

    def test_plural_still_matches(self):
        category = Category(key="t", title="T", rules=((("diaria",),),))
        self.assertTrue(category.matches(normalize("Diárias com desconto")))


if __name__ == "__main__":
    unittest.main()
