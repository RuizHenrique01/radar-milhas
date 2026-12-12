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

    def test_flight_without_destination(self):
        self.assertEqual(key("Emita passagens nacionais na LATAM a partir de 4.602 milhas + taxas"), "flights")

    def test_card_sign_up_bonus_is_earning_not_flight(self):
        self.assertEqual(key("Receba até 40 mil milhas na adesão do Cartão LATAM Pass Itaú"), "earn_latam_pass")

    def test_transfer_from_other_partner_ignores_min_bonus(self):
        self.assertEqual(
            key("LATAM Pass oferece 50% de bônus na transferência de pontos do Premmia"),
            "earn_latam_pass",
        )

    def test_livelo_transfer_below_min_bonus_does_not_fall_into_earning(self):
        self.assertIsNone(key("Livelo dá 60% de bônus na transferência para LATAM Pass"))

    def test_livelo_earning_safety_net(self):
        self.assertEqual(key("Ganhe 5 mil pontos Livelo na adesão do cartão Bradesco"), "earn_livelo")
        self.assertEqual(key("Pontos em dobro Livelo no Clube de Vantagens Vivo"), "earn_livelo")

    def test_specific_store_keeps_shopping_category(self):
        self.assertEqual(key("Ganhe 10 pontos Livelo por real na Amazon"), "shopping")

    def test_livelo_transfer_to_other_program_is_ignored(self):
        self.assertIsNone(key("Livelo oferece até 80% de bônus na transferência para a Smiles"))
        self.assertIsNone(key("Ganhe 100% de bônus ao transferir Livelo para o Azul Fidelidade"))

    def test_latam_pass_store_coupon_is_ignored(self):
        self.assertIsNone(key("LATAM Pass oferece cupom de 30% de desconto na Shopee"))

    def test_hotel_without_points_is_ignored(self):
        self.assertIsNone(key("Hotéis em Gramado com diárias a partir de R$ 250"))

    def test_club_with_milheiro_is_points_purchase(self):
        self.assertEqual(
            key("Último dia para receber 24 mil pontos ao assinar o Clube Livelo Essencial – Milheiro a partir de R$ 22,45"),
            "points_purchase",
        )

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
