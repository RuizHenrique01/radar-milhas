"""Use case: read the sources, alert the relevant new promotions and refresh the promotions page."""
from __future__ import annotations

import logging

from application.dtos.monitor_result import MonitorResult
from application.ports.notifier import Notifier
from application.ports.page_publisher import PagePublisher
from application.ports.promotion_source import PromotionSource
from application.ports.seen_promotions_repository import SeenPromotionsRepository
from domain.entities.promotion import Promotion
from domain.services.category_catalog import CATEGORIES
from domain.services.promotion_classifier import classify, group_by_category
from domain.value_objects.category import Category

log = logging.getLogger(__name__)


class MonitorPromotions:
    def __init__(
        self,
        feeds: list[str],
        source: PromotionSource,
        repository: SeenPromotionsRepository,
        notifier: Notifier,
        min_bonus: int = 100,
        page_publisher: PagePublisher | None = None,
    ) -> None:
        self.feeds = feeds
        self.source = source
        self.repository = repository
        self.notifier = notifier
        self.min_bonus = min_bonus
        self.page_publisher = page_publisher

    def execute(self) -> MonitorResult:
        candidates = self._fetch_all()

        classified = [(cat, p) for p in candidates if (cat := classify(p.title, self.min_bonus))]
        new = [(cat, p) for cat, p in classified if self.repository.register_if_new(p.link)]

        if new:
            self.notifier.send(group_by_category(new))

        page_published = self._publish_page(classified)

        result = MonitorResult(
            read=len(candidates),
            relevant=len(classified),
            new=len(new),
            by_category={c.key: sum(1 for cat, _ in new if cat.key == c.key) for c in CATEGORIES},
            page_published=page_published,
        )
        log.info("monitor result: %s", result)
        return result

    def _publish_page(self, classified: list[tuple[Category, Promotion]]) -> bool:
        """Publish every relevant promotion (not only the new ones). A failure here must not break the alert."""
        if self.page_publisher is None:
            return False
        unique = list({p.link: (cat, p) for cat, p in classified}.values())
        try:
            self.page_publisher.publish(group_by_category(unique))
            return True
        except Exception as e:
            log.warning("Failed to publish promotions page: %s", e)
            return False

    def _fetch_all(self) -> list[Promotion]:
        candidates: list[Promotion] = []
        for url in self.feeds:
            try:
                candidates += self.source.fetch(url)
            except Exception as e:  # one broken feed must not stop the others
                log.warning("Failed to read feed %s: %s", url, e)
        return candidates
