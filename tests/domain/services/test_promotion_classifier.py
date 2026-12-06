import unittest

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from domain.services.promotion_classifier import classify, group_by_category, highest_percentage


def key(title: str, min_bonus: int = 100):
    category = classify(title, min_bonus)
    return category.key if category else None


class TestClassify(unittest.TestCase):
    def test_transfer_above_min_bonus(self):
        self.assertEqual(key("Livelo dá 100% de bônus na transferência para LATAM Pass"), "transfer")

    def test_transfer_below_min_bonus_is_ignored(self):
        self.assertIsNone(key("Livelo oferece 60% de bônus ao transferir para LATAM Pass"))

    def test_transfer_without_percentage_passes(self):
        self.assertEqual(key("Transferência bonificada Livelo LATAM Pass volta hoje"), "transfer")

    def test_points_purchase(self):
        self.assertEqual(key("Compre pontos Livelo com até 50% de desconto"), "points_purchase")

    def test_flight_to_chile(self):
        self.assertEqual(key("LATAM Pass: voos para Santiago a partir de 18 mil milhas"), "flights")

    def test_flight_to_gramado_via_porto_alegre(self):
        self.assertEqual(key("Resgates LATAM para Porto Alegre por 7 mil pontos"), "flights")

    def test_hotel_at_destination(self):
        self.assertEqual(key("Hotéis em Gramado com diárias a partir de R$ 250"), "hotels")

    def test_hotel_earning_livelo_points(self):
        self.assertEqual(key("Booking dá 10 pontos Livelo por real em reservas"), "hotels")

    def test_shopping_uber_and_localiza(self):
        self.assertEqual(key("Uber volta a dar pontos Livelo em corridas"), "shopping")
        self.assertEqual(key("Localiza paga 15 pontos Livelo por real"), "shopping")

    def test_shopping_amazon(self):
        self.assertEqual(key("Amazon com 6 pontos Livelo por real hoje"), "shopping")

    def test_irrelevant(self):
        self.assertIsNone(key("Azul tem passagens a partir de 3.120 pontos"))
        self.assertIsNone(key("Smiles oferece 80% de bônus para clientes Itaú"))


class TestHighestPercentage(unittest.TestCase):
    def test_returns_highest(self):
        self.assertEqual(highest_percentage("ate 80% ou 100% de bonus"), 100)

    def test_none_when_absent(self):
        self.assertIsNone(highest_percentage("sem percentual"))


class TestGroupByCategory(unittest.TestCase):
    def test_keeps_priority_order_and_skips_empty(self):
        by_key = {c.key: c for c in CATEGORIES}
        p1 = Promotion("a", "https://x/1", "", "")
        p2 = Promotion("b", "https://x/2", "", "")

        groups = group_by_category([(by_key["shopping"], p1), (by_key["transfer"], p2)])

        self.assertEqual([c.key for c, _ in groups], ["transfer", "shopping"])


if __name__ == "__main__":
    unittest.main()
