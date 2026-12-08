import tempfile
import unittest
from pathlib import Path
from unittest import mock

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.local.file_page_publisher import FilePagePublisher


class TestFilePagePublisher(unittest.TestCase):
    def test_writes_page_to_file(self):
        groups = [(CATEGORIES[0], [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1", "today", "f")])]

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.html"
            with mock.patch("builtins.print"):
                FilePagePublisher(path).publish(groups)

            self.assertIn("https://x/1", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
