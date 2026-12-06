"""SeenPromotionsRepository adapter backed by DynamoDB (items expire via TTL)."""
from __future__ import annotations

import time

import boto3
from botocore.exceptions import ClientError


class DynamoDbSeenPromotions:
    def __init__(self, table: str, ttl_days: int = 30, client=None) -> None:
        self.table = table
        self.ttl_days = ttl_days
        self.client = client or boto3.client("dynamodb")

    def register_if_new(self, link: str) -> bool:
        try:
            self.client.put_item(
                TableName=self.table,
                Item={
                    "link": {"S": link},
                    "expires_at": {"N": str(int(time.time()) + self.ttl_days * 86400)},
                },
                ConditionExpression="attribute_not_exists(link)",
            )
            return True
        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return False
            raise
