import unittest

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.formatters.alert_formatter import NON_MEMBER_WARNING, build_html, build_subject, build_text

TRANSFER = next(c for c in CATEGORIES if c.key == "transfer")
SHOPPING = next(c for c in CATEGORIES if c.key == "shopping")


class TestAlertFormatter(unittest.TestCase):
    def setUp(self):
        self.groups = [
            (TRANSFER, [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1", "today", "f")]),
            (SHOPPING, [Promotion("<b>Uber</b> pontos Livelo", "https://x/2", "today", "f")]),
        ]

    def test_subject_counts_alerts_and_uses_main_category(self):
        self.assertTrue(build_subject(self.groups).startswith("🔁 2 alerta(s)"))

    def test_club_warning_only_for_non_members(self):
        self.assertIn(NON_MEMBER_WARNING, build_text(self.groups, club_member=False))
        self.assertNotIn(NON_MEMBER_WARNING, build_text(self.groups, club_member=True))

    def test_html_escapes_feed_titles(self):
        body = build_html(self.groups, club_member=True)
        self.assertIn("&lt;b&gt;Uber&lt;/b&gt;", body)
        self.assertNotIn("<b>Uber</b>", body)


if __name__ == "__main__":
    unittest.main()
