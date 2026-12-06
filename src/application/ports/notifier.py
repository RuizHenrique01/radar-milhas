from __future__ import annotations

from typing import Protocol

from domain.entities.promotion import PromotionGroups


class Notifier(Protocol):
    """Output port: delivers the alert to the user (e-mail, console...)."""

    def send(self, groups: PromotionGroups) -> None: ...
