import os
import unittest
from unittest import mock

from domain.entities.promotion import Promotion
from entrypoints.lambdas.promotion_monitor import handler
from infra.aws.dynamodb_seen_promotions import DynamoDbSeenPromotions
from infra.aws.ses_notifier import SesNotifier
from infra.local.in_memory import ConsoleNotifier, InMemoryRepository


class TestSettings(unittest.TestCase):
    @mock.patch.dict(os.environ, {"FEEDS": "https://a, https://b", "MIN_BONUS": "80",
                                  "CLUB_MEMBER": "true", "DRY_RUN": "1",
                                  "EMAIL_TO": "a@example.com, b@example.com"}, clear=True)
    def test_reads_environment(self):
        settings = handler.Settings.from_env()

        self.assertEqual(settings.feeds, ["https://a", "https://b"])
        self.assertEqual(settings.min_bonus, 80)
        self.assertTrue(settings.club_member)
        self.assertTrue(settings.dry_run)
        self.assertEqual(settings.email_to, ("a@example.com", "b@example.com"))

    def test_validate_requires_aws_settings_outside_dry_run(self):
        settings = handler.Settings(feeds=[], min_bonus=100, club_member=False, dry_run=False)

        with self.assertRaisesRegex(ValueError, "TABLE_NAME, EMAIL_FROM, EMAIL_TO"):
            settings.validate()

    def test_validate_ignores_aws_settings_in_dry_run(self):
        handler.Settings(feeds=[], min_bonus=100, club_member=False, dry_run=True).validate()


class TestBuildUseCase(unittest.TestCase):
    def test_dry_run_uses_local_adapters(self):
        use_case = handler.build_use_case(
            handler.Settings(feeds=[], min_bonus=100, club_member=False, dry_run=True)
        )

        self.assertIsInstance(use_case.repository, InMemoryRepository)
        self.assertIsInstance(use_case.notifier, ConsoleNotifier)

    @mock.patch("infra.aws.ses_notifier.boto3")
    @mock.patch("infra.aws.dynamodb_seen_promotions.boto3")
    def test_production_uses_aws_adapters(self, _dynamodb_boto3, _ses_boto3):
        use_case = handler.build_use_case(handler.Settings(
            feeds=[], min_bonus=100, club_member=False, dry_run=False,
            table_name="table", email_from="from@example.com", email_to=("to@example.com",),
        ))

        self.assertIsInstance(use_case.repository, DynamoDbSeenPromotions)
        self.assertIsInstance(use_case.notifier, SesNotifier)


class TestLambdaHandler(unittest.TestCase):
    @mock.patch.dict(os.environ, {"DRY_RUN": "1", "FEEDS": "https://feed"}, clear=False)
    @mock.patch.object(handler, "RssClient")
    def test_dry_run_returns_plain_dict(self, rss_client):
        rss_client.return_value.fetch.return_value = [
            Promotion("Localiza paga 15 pontos Livelo por real", "https://x/1", "today", "https://feed"),
        ]

        with mock.patch("builtins.print"):
            result = handler.lambda_handler({}, None)

        self.assertIsInstance(result, dict)
        self.assertEqual(result["new"], 1)
        self.assertEqual(result["by_category"]["shopping"], 1)


if __name__ == "__main__":
    unittest.main()
