"""Formats the alert for delivery channels. User-facing text stays in pt-BR."""
from __future__ import annotations

import html

from domain.entities.promotion import PromotionGroups

NON_MEMBER_WARNING = (
    "Você não assina clube Livelo/LATAM Pass: o percentual anunciado costuma ser o "
    "de assinantes. Confira o bônus para não assinantes antes de transferir ou comprar."
)


def build_subject(groups: PromotionGroups) -> str:
    total = sum(len(items) for _, items in groups)
    category, items = groups[0]
    emoji = category.title.split()[0]
    return f"{emoji} {total} alerta(s): {items[0].title[:70]}"


def build_text(groups: PromotionGroups, club_member: bool) -> str:
    parts = []
    for category, items in groups:
        lines = "\n".join(f"- {p.title}\n  {p.link}" for p in items)
        warning = f"\n  ⚠️ {NON_MEMBER_WARNING}" if category.club_warning and not club_member else ""
        parts.append(f"{category.title}\n{lines}{warning}")
    return "\n\n".join(parts)


def build_html(groups: PromotionGroups, club_member: bool) -> str:
    sections = []
    for category, items in groups:
        list_items = "".join(
            f'<li style="margin-bottom:10px"><a href="{html.escape(p.link)}">'
            f"{html.escape(p.title)}</a><br><small>{html.escape(p.date)}</small></li>"
            for p in items
        )
        warning = (
            f'<p style="background:#fff4e5;padding:8px;border-radius:6px">⚠️ '
            f"{html.escape(NON_MEMBER_WARNING)}</p>"
            if category.club_warning and not club_member else ""
        )
        sections.append(f"<h3>{html.escape(category.title)}</h3><ul>{list_items}</ul>{warning}")
    return "<h2>Radar de milhas</h2>" + "".join(sections)
