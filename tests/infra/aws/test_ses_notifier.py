import unittest
from unittest import mock

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.aws.ses_notifier import SesNotifier


class TestSesNotifier(unittest.TestCase):
    def test_sends_to_configured_recipients(self):
        client = mock.Mock()
        groups = [(CATEGORIES[0], [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1", "today", "f")])]

        SesNotifier("from@example.com", ["to@example.com"], client=client).send(groups)

        kwargs = client.send_email.call_args.kwargs
        self.assertEqual(kwargs["Source"], "from@example.com")
        self.assertEqual(kwargs["Destination"], {"ToAddresses": ["to@example.com"]})
        self.assertIn("Html", kwargs["Message"]["Body"])


if __name__ == "__main__":
    unittest.main()
