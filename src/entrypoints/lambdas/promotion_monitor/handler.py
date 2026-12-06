"""
Lambda entrypoint (composition root) for the MonitorPromotions use case.

Only job: read configuration, pick the concrete adapters, run the use case and
convert the result to what Lambda expects. No business rules here.

Local run, no AWS (from the src folder):
    DRY_RUN=1 python -m entrypoints.lambdas.promotion_monitor.handler
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from application.use_cases.monitor_promotions import MonitorPromotions
from infra.aws.dynamodb_seen_promotions import DynamoDbSeenPromotions
from infra.aws.ses_notifier import SesNotifier
from infra.feeds.rss_client import RssClient
from infra.local.in_memory import ConsoleNotifier, InMemoryRepository

logging.getLogger().setLevel(logging.INFO)

DEFAULT_FEEDS = "https://www.melhoresdestinos.com.br/feed,https://passageirodeprimeira.com/feed/"


def _split(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    feeds: list[str]
    min_bonus: int
    club_member: bool
    dry_run: bool
    table_name: str = ""
    email_from: str = ""
    email_to: tuple[str, ...] = ()

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            feeds=_split(os.environ.get("FEEDS", DEFAULT_FEEDS)),
            min_bonus=int(os.environ.get("MIN_BONUS", "100")),
            club_member=os.environ.get("CLUB_MEMBER", "false").lower() == "true",
            dry_run=os.environ.get("DRY_RUN", "0") == "1",
            table_name=os.environ.get("TABLE_NAME", ""),
            email_from=os.environ.get("EMAIL_FROM", ""),
            email_to=tuple(_split(os.environ.get("EMAIL_TO", ""))),
        )

    def validate(self) -> None:
        if self.dry_run:
            return
        missing = [name for name, value in (
            ("TABLE_NAME", self.table_name),
            ("EMAIL_FROM", self.email_from),
            ("EMAIL_TO", self.email_to),
        ) if not value]
        if missing:
            raise ValueError(f"Missing environment variables: {', '.join(missing)}")


def build_use_case(settings: Settings) -> MonitorPromotions:
    settings.validate()

    if settings.dry_run:
        repository = InMemoryRepository()
        notifier = ConsoleNotifier(settings.club_member)
    else:
        repository = DynamoDbSeenPromotions(table=settings.table_name)
        notifier = SesNotifier(
            sender=settings.email_from,
            recipients=list(settings.email_to),
            club_member=settings.club_member,
        )

    return MonitorPromotions(settings.feeds, RssClient(), repository, notifier, settings.min_bonus)


def lambda_handler(event, context):
    return build_use_case(Settings.from_env()).execute().to_dict()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(lambda_handler({}, None))
