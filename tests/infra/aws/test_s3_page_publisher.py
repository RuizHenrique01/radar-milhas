import unittest
from datetime import datetime, timezone
from unittest import mock

from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from infra.aws.s3_page_publisher import CACHE_CONTROL, S3PagePublisher


class TestS3PagePublisher(unittest.TestCase):
    def test_uploads_html_page_to_bucket(self):
        client = mock.Mock()
        groups = [(CATEGORIES[0], [Promotion("Livelo 100% bônus LATAM Pass", "https://x/1", "today", "f")])]
        publisher = S3PagePublisher(
            "my-bucket", client=client, now=lambda: datetime(2026, 12, 8, tzinfo=timezone.utc),
        )

        publisher.publish(groups)

        kwargs = client.put_object.call_args.kwargs
        self.assertEqual(kwargs["Bucket"], "my-bucket")
        self.assertEqual(kwargs["Key"], "index.html")
        self.assertEqual(kwargs["ContentType"], "text/html; charset=utf-8")
        self.assertEqual(kwargs["CacheControl"], CACHE_CONTROL)
        self.assertIn("https://x/1", kwargs["Body"].decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
