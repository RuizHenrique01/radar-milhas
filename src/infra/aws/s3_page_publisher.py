"""PagePublisher adapter: writes the promotions page to S3 (served by CloudFront)."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone

import boto3

from domain.entities.promotion import PromotionGroups
from infra.formatters.page_formatter import build_page

# The page changes at most once per run; a short cache keeps CloudFront cheap and the page fresh.
CACHE_CONTROL = "public, max-age=300"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class S3PagePublisher:
    def __init__(
        self,
        bucket: str,
        key: str = "index.html",
        club_member: bool = False,
        client=None,
        now: Callable[[], datetime] = _utc_now,
    ) -> None:
        self.bucket = bucket
        self.key = key
        self.club_member = club_member
        self.client = client or boto3.client("s3")
        self.now = now

    def publish(self, groups: PromotionGroups) -> None:
        page = build_page(groups, self.club_member, self.now())
        self.client.put_object(
            Bucket=self.bucket,
            Key=self.key,
            Body=page.encode("utf-8"),
            ContentType="text/html; charset=utf-8",
            CacheControl=CACHE_CONTROL,
        )
