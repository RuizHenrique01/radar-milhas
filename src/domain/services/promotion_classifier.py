"""Domain service: decides if a promotion is relevant, which category it belongs to, and how to group them."""
from __future__ import annotations

import re

from domain.entities.promotion import Promotion, PromotionGroups
from domain.services.category_catalog import CATEGORIES
from domain.value_objects.category import Category, normalize


def highest_percentage(normalized_title: str) -> int | None:
    values = [int(x) for x in re.findall(r"(\d{2,3})\s*%", normalized_title)]
    return max(values) if values else None


def classify(
    title: str,
    min_bonus: int = 0,
    categories: tuple[Category, ...] = CATEGORIES,
) -> Category | None:
    """Return the promotion's category, or None if it is not relevant."""
    normalized = normalize(title)
    for category in categories:
        if not category.matches(normalized):
            continue
        if category.uses_min_bonus and min_bonus:
            pct = highest_percentage(normalized)
            if pct is not None and pct < min_bonus:
                return None
        return category
    return None


def group_by_category(
    classified: list[tuple[Category, Promotion]],
    categories: tuple[Category, ...] = CATEGORIES,
) -> PromotionGroups:
    """Group promotions keeping the categories' priority order; empty categories are skipped."""
    groups: PromotionGroups = []
    for category in categories:
        items = [p for c, p in classified if c.key == category.key]
        if items:
            groups.append((category, items))
    return groups
