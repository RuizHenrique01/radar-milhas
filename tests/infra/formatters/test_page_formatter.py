import unittest
from datetime import datetime, timezone

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.formatters.alert_formatter import NON_MEMBER_WARNING
from infra.formatters.page_formatter import build_page, format_date, source_name

TRANSFER = next(c for c in CATEGORIES if c.key == "transfer")
SHOPPING = next(c for c in CATEGORIES if c.key == "shopping")
UPDATED_AT = datetime(2026, 12, 8, 23, 0, tzinfo=timezone.utc)


class TestPageFormatter(unittest.TestCase):
    def setUp(self):
        self.groups = [
            (TRANSFER, [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1",
                                  "Tue, 08 Dec 2026 14:30:00 +0000", "https://www.melhoresdestinos.com.br/feed")]),
            (SHOPPING, [
                Promotion("<script>alert(1)</script> Uber pontos Livelo", "https://x/2",
                          "Mon, 07 Dec 2026 10:00:00 +0000", "https://passageirodeprimeira.com/feed/"),
                Promotion("Amazon dá pontos Livelo", "https://x/3",
                          "Tue, 08 Dec 2026 09:00:00 +0000", "https://passageirodeprimeira.com/feed/"),
            ]),
        ]

    def test_is_a_complete_html_document_in_pt_br(self):
        page = build_page(self.groups, club_member=True, updated_at=UPDATED_AT)

        self.assertTrue(page.startswith("<!DOCTYPE html>"))
        self.assertIn('lang="pt-BR"', page)
        self.assertIn("3 promoção(ões) relevante(s)", page)

    def test_shows_update_time_in_manaus(self):
        page = build_page(self.groups, club_member=True, updated_at=UPDATED_AT)

        self.assertIn("08/12/2026 às 19:00", page)

    def test_escapes_feed_titles(self):
        page = build_page(self.groups, club_member=True, updated_at=UPDATED_AT)

        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)

    def test_links_open_safely_in_new_tab(self):
        page = build_page(self.groups, club_member=True, updated_at=UPDATED_AT)

        self.assertIn('rel="noopener noreferrer"', page)

    def test_newest_promotion_first_inside_category(self):
        page = build_page(self.groups, club_member=True, updated_at=UPDATED_AT)

        self.assertLess(page.index("https://x/3"), page.index("https://x/2"))

    def test_club_warning_only_for_non_members(self):
        self.assertIn(NON_MEMBER_WARNING, build_page(self.groups, club_member=False, updated_at=UPDATED_AT))
        self.assertNotIn(NON_MEMBER_WARNING, build_page(self.groups, club_member=True, updated_at=UPDATED_AT))

    def test_empty_state(self):
        page = build_page([], club_member=False, updated_at=UPDATED_AT)

        self.assertIn("Nenhuma promoção relevante", page)

    def test_format_date_converts_to_manaus_and_keeps_unknown_formats(self):
        self.assertEqual(format_date("Tue, 08 Dec 2026 14:30:00 +0000"), "08/12 às 10:30")
        self.assertEqual(format_date("today"), "today")

    def test_source_name_is_the_blog_domain(self):
        self.assertEqual(source_name("https://www.melhoresdestinos.com.br/feed"), "melhoresdestinos.com.br")


if __name__ == "__main__":
    unittest.main()
