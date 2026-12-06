from __future__ import annotations

from typing import Protocol


class SeenPromotionsRepository(Protocol):
    """Output port: remembers which promotions were already alerted."""

    def register_if_new(self, link: str) -> bool:
        """Register the link. True if it is new, False if already alerted."""
        ...
