"""PagePublisher adapter for DRY_RUN: writes the page to a local file to preview in the browser."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

from domain.entities.promotion import PromotionGroups
from infra.formatters.page_formatter import build_page


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class FilePagePublisher:
    def __init__(
        self,
        path: str | Path,
        club_member: bool = False,
        now: Callable[[], datetime] = _utc_now,
    ) -> None:
        self.path = Path(path)
        self.club_member = club_member
        self.now = now

    def publish(self, groups: PromotionGroups) -> None:
        self.path.write_text(build_page(groups, self.club_member, self.now()), encoding="utf-8")
        print(f"\n[DRY_RUN] Page written to {self.path.resolve()}\n")
