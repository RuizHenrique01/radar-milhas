"""
Category value object.

A rule is a list of GROUPS. A title matches a rule when it contains at least one
term from EACH group (AND between groups, OR inside a group).
A term must be a whole word (an "s" plural is accepted): "uber" does not match
"Uberlandia", but "diaria" still matches "diarias".
A category matches when ANY of its rules matches and none of its "excludes" terms
appears in the title.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field


def normalize(text: str) -> str:
    """Lowercase and strip accents, so 'Bônus' matches 'bonus'."""
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return without_accents.lower()


def _word_pattern(terms: tuple[str, ...]) -> re.Pattern:
    """Any of the terms as a whole word; an "s" plural is accepted."""
    return re.compile(r"\b(?:" + "|".join(re.escape(normalize(term)) for term in terms) + r")s?\b")


@dataclass(frozen=True)
class Category:
    key: str
    title: str
    rules: tuple[tuple[tuple[str, ...], ...], ...]
    uses_min_bonus: bool = False
    club_warning: bool = False
    excludes: tuple[str, ...] = ()
    _normalized_rules: tuple = field(init=False, repr=False, compare=False)
    _excludes_pattern: re.Pattern | None = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        # One regex per group: any of its terms as a whole word, optional plural "s".
        compiled = tuple(
            tuple(
                _word_pattern(group)
                for group in rule
            )
            for rule in self.rules
        )
        object.__setattr__(self, "_normalized_rules", compiled)
        object.__setattr__(self, "_excludes_pattern", _word_pattern(self.excludes) if self.excludes else None)

    def matches(self, normalized_title: str) -> bool:
        if self._excludes_pattern and self._excludes_pattern.search(normalized_title):
            return False
        return any(
            all(group.search(normalized_title) for group in rule)
            for rule in self._normalized_rules
        )
