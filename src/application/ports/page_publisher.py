from __future__ import annotations

from typing import Protocol

from domain.entities.promotion import PromotionGroups


class PagePublisher(Protocol):
    """Output port: publishes a page with the promotions currently relevant (S3, local file...)."""

    def publish(self, groups: PromotionGroups) -> None: ...
