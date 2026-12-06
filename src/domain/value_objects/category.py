"""
Category value object.

A rule is a list of GROUPS. A title matches a rule when it contains at least one
term from EACH group (AND between groups, OR inside a group).
A category matches when ANY of its rules matches.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field


def normalize(text: str) -> str:
    """Lowercase and strip accents, so 'Bônus' matches 'bonus'."""
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return without_accents.lower()


@dataclass(frozen=True)
class Category:
    key: str
    title: str
    rules: tuple[tuple[tuple[str, ...], ...], ...]
    uses_min_bonus: bool = False
    club_warning: bool = False
    _normalized_rules: tuple = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        normalized = tuple(
            tuple(tuple(normalize(term) for term in group) for group in rule) for rule in self.rules
        )
        object.__setattr__(self, "_normalized_rules", normalized)

    def matches(self, normalized_title: str) -> bool:
        return any(
            all(any(term in normalized_title for term in group) for group in rule)
            for rule in self._normalized_rules
        )
