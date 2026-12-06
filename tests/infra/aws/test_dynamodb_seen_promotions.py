import unittest
from unittest import mock

from botocore.exceptions import ClientError

from infra.aws.dynamodb_seen_promotions import DynamoDbSeenPromotions


def error(code):
    return ClientError({"Error": {"Code": code, "Message": ""}}, "PutItem")


class TestDynamoDbSeenPromotions(unittest.TestCase):
    def setUp(self):
        self.client = mock.Mock()
        self.repository = DynamoDbSeenPromotions("table", client=self.client)

    def test_new_link(self):
        self.assertTrue(self.repository.register_if_new("https://x/1"))
        kwargs = self.client.put_item.call_args.kwargs
        self.assertEqual(kwargs["ConditionExpression"], "attribute_not_exists(link)")
        self.assertIn("expires_at", kwargs["Item"])

    def test_link_already_seen(self):
        self.client.put_item.side_effect = error("ConditionalCheckFailedException")
        self.assertFalse(self.repository.register_if_new("https://x/1"))

    def test_other_errors_are_raised(self):
        self.client.put_item.side_effect = error("AccessDeniedException")
        with self.assertRaises(ClientError):
            self.repository.register_if_new("https://x/1")


if __name__ == "__main__":
    unittest.main()
