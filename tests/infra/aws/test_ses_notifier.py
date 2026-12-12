import unittest
from unittest import mock

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.aws.ses_notifier import SesNotifier


class TestSesNotifier(unittest.TestCase):
    groups = [(CATEGORIES[0], [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1", "today", "f")])]

    def test_sends_to_configured_recipients(self):
        client = mock.Mock()
        groups = [(CATEGORIES[0], [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1", "today", "f")])]

        SesNotifier("from@example.com", ["to@example.com"], client=client).send(groups)

        kwargs = client.send_email.call_args.kwargs
        self.assertEqual(kwargs["Source"], "Radar de Milhas <from@example.com>")
        self.assertEqual(kwargs["Destination"], {"ToAddresses": ["to@example.com"]})
        self.assertIn("Html", kwargs["Message"]["Body"])

    def test_custom_sender_name(self):
        client = mock.Mock()
        SesNotifier("from@example.com", ["to@example.com"], sender_name="Meu Radar", client=client).send(self.groups)
        self.assertEqual(client.send_email.call_args.kwargs["Source"], "Meu Radar <from@example.com>")

    def test_empty_sender_name_uses_bare_address(self):
        client = mock.Mock()
        SesNotifier("from@example.com", ["to@example.com"], sender_name="", client=client).send(self.groups)
        self.assertEqual(client.send_email.call_args.kwargs["Source"], "from@example.com")


if __name__ == "__main__":
    unittest.main()
