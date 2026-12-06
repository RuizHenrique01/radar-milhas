"""Use case: read the sources, keep the relevant and new promotions, and alert them."""
from __future__ import annotations

import logging

from application.dtos.monitor_result import MonitorResult
from application.ports.notifier import Notifier
from application.ports.promotion_source import PromotionSource
from application.ports.seen_promotions_repository import SeenPromotionsRepository
from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from domain.services.promotion_classifier import classify, group_by_category

log = logging.getLogger(__name__)


class MonitorPromotions:
    def __init__(
        self,
        feeds: list[str],
        source: PromotionSource,
        repository: SeenPromotionsRepository,
        notifier: Notifier,
        min_bonus: int = 100,
    ) -> None:
        self.feeds = feeds
        self.source = source
        self.repository = repository
        self.notifier = notifier
        self.min_bonus = min_bonus

    def execute(self) -> MonitorResult:
        candidates = self._fetch_all()

        classified = [(cat, p) for p in candidates if (cat := classify(p.title, self.min_bonus))]
        new = [(cat, p) for cat, p in classified if self.repository.register_if_new(p.link)]

        if new:
            self.notifier.send(group_by_category(new))

        result = MonitorResult(
            read=len(candidates),
            relevant=len(classified),
            new=len(new),
            by_category={c.key: sum(1 for cat, _ in new if cat.key == c.key) for c in CATEGORIES},
        )
        log.info("monitor result: %s", result)
        return result

    def _fetch_all(self) -> list[Promotion]:
        candidates: list[Promotion] = []
        for url in self.feeds:
            try:
                candidates += self.source.fetch(url)
            except Exception as e:  # one broken feed must not stop the others
                log.warning("Failed to read feed %s: %s", url, e)
        return candidates
