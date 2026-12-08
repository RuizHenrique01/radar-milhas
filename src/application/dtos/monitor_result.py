"""Output DTO of the MonitorPromotions use case."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class MonitorResult:
    read: int
    relevant: int
    new: int
    by_category: dict[str, int] = field(default_factory=dict)
    page_published: bool = False

    def to_dict(self) -> dict:
        return asdict(self)
