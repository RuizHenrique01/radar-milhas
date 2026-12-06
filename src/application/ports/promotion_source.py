from __future__ import annotations

from typing import Protocol

from domain.entities.promotion import Promotion


class PromotionSource(Protocol):
    """Output port: where promotions come from (e.g. RSS feeds)."""

    def fetch(self, url: str) -> list[Promotion]: ...
