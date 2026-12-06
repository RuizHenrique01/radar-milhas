"""Local adapters (no AWS) for DRY_RUN and tests."""
from __future__ import annotations

from domain.entities.promotion import PromotionGroups
from infra.formatters.alert_formatter import build_subject, build_text


class InMemoryRepository:
    """SeenPromotionsRepository kept in memory (lost when the process ends)."""

    def __init__(self) -> None:
        self.seen: set[str] = set()

    def register_if_new(self, link: str) -> bool:
        if link in self.seen:
            return False
        self.seen.add(link)
        return True


class ConsoleNotifier:
    """Notifier that prints the alert to the terminal."""

    def __init__(self, club_member: bool = False) -> None:
        self.club_member = club_member
        self.sent: list[PromotionGroups] = []

    def send(self, groups: PromotionGroups) -> None:
        self.sent.append(groups)
        print(f"\n[DRY_RUN] Subject: {build_subject(groups)}\n")
        print(build_text(groups, self.club_member) + "\n")
