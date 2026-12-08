"""Builds the promotions web page (a single static HTML file). User-facing text stays in pt-BR."""
from __future__ import annotations

import html
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

from domain.entities.promotion import Promotion, PromotionGroups
from infra.formatters.alert_formatter import NON_MEMBER_WARNING

# Manaus has no daylight saving time, so a fixed offset is enough (and needs no tzdata).
DISPLAY_TZ = timezone(timedelta(hours=-4))

STYLE = """
:root{--bg:#f5f6f8;--card:#fff;--text:#1d2330;--muted:#667085;--line:#e4e7ec;--accent:#c2185b;
--warn-bg:#fff4e5;--warn-text:#7a4b00;--chip:#eef0f4}
@media (prefers-color-scheme:dark){:root{--bg:#0f1218;--card:#181c24;--text:#e8eaf0;--muted:#98a2b3;
--line:#2a303c;--accent:#f06292;--warn-bg:#3a2c12;--warn-text:#ffd28a;--chip:#232834}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);
font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 16px 48px}
header h1{margin:0;font-size:1.6rem}
header p{margin:4px 0 0;color:var(--muted);font-size:.9rem}
nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 8px}
nav a{background:var(--chip);color:var(--text);text-decoration:none;padding:6px 12px;
border-radius:999px;font-size:.85rem}
nav a b{color:var(--accent)}
section{margin-top:28px}
h2{font-size:1.1rem;margin:0 0 12px}
ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}
li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
li a{color:var(--text);font-weight:600;text-decoration:none}
li a:hover{color:var(--accent);text-decoration:underline}
.meta{display:block;color:var(--muted);font-size:.8rem;margin-top:4px}
.warning{background:var(--warn-bg);color:var(--warn-text);border-radius:10px;padding:10px 12px;
font-size:.85rem;margin-top:10px}
.empty{background:var(--card);border:1px dashed var(--line);border-radius:12px;padding:24px;
text-align:center;color:var(--muted);margin-top:24px}
footer{margin-top:40px;color:var(--muted);font-size:.8rem;text-align:center}
"""


def _parse_date(raw: str) -> datetime | None:
    try:
        parsed = parsedate_to_datetime(raw)
    except (TypeError, ValueError, IndexError):
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def format_date(raw: str) -> str:
    """RSS date (RFC 2822) -> '07/12 às 10:30' in Manaus time. Unknown formats are shown as they came."""
    parsed = _parse_date(raw)
    if parsed is None:
        return raw
    return parsed.astimezone(DISPLAY_TZ).strftime("%d/%m às %H:%M")


def source_name(url: str) -> str:
    host = urlparse(url).hostname or url
    return host.removeprefix("www.")


def _newest_first(items: list[Promotion]) -> list[Promotion]:
    oldest = datetime.min.replace(tzinfo=timezone.utc)
    return sorted(items, key=lambda p: _parse_date(p.date) or oldest, reverse=True)


def _anchor(key: str) -> str:
    return f"cat-{html.escape(key)}"


def _item(p: Promotion) -> str:
    meta = " · ".join(part for part in (html.escape(format_date(p.date)), html.escape(source_name(p.source))) if part)
    return (
        f'<li><a href="{html.escape(p.link)}" target="_blank" rel="noopener noreferrer">'
        f'{html.escape(p.title)}</a><span class="meta">{meta}</span></li>'
    )


def build_page(groups: PromotionGroups, club_member: bool, updated_at: datetime) -> str:
    total = sum(len(items) for _, items in groups)
    updated = updated_at.astimezone(DISPLAY_TZ).strftime("%d/%m/%Y às %H:%M")

    nav = "".join(
        f'<a href="#{_anchor(category.key)}">{html.escape(category.title)} <b>{len(items)}</b></a>'
        for category, items in groups
    )

    sections = []
    for category, items in groups:
        warning = (
            f'<p class="warning">⚠️ {html.escape(NON_MEMBER_WARNING)}</p>'
            if category.club_warning and not club_member else ""
        )
        list_items = "".join(_item(p) for p in _newest_first(items))
        sections.append(
            f'<section id="{_anchor(category.key)}"><h2>{html.escape(category.title)}</h2>'
            f"<ul>{list_items}</ul>{warning}</section>"
        )

    body = (
        f"<nav>{nav}</nav>{''.join(sections)}" if groups
        else '<p class="empty">Nenhuma promoção relevante nos blogs agora. Volte mais tarde ✈️</p>'
    )
    summary = f"{total} promoção(ões) relevante(s)" if total else "Sem promoções relevantes"

    return (
        "<!DOCTYPE html>"
        '<html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="robots" content="noindex, nofollow">'
        "<title>Radar de Milhas</title>"
        f"<style>{STYLE}</style></head><body><main>"
        f"<header><h1>✈️ Radar de Milhas</h1><p>{summary} · atualizado em {updated} (horário de Manaus)</p></header>"
        f"{body}"
        "<footer>Gerado automaticamente a partir do RSS público dos blogs de milhas.</footer>"
        "</main></body></html>"
    )
