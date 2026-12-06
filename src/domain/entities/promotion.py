"""Promotion entity: a deal published by a source, identified by its link."""
from __future__ import annotations

from dataclasses import dataclass

from domain.value_objects.category import Category


@dataclass(frozen=True)
class Promotion:
    title: str
    link: str
    date: str
    source: str


# New promotions grouped by category, in priority order
PromotionGroups = list[tuple[Category, list[Promotion]]]
