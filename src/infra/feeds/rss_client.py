"""PromotionSource adapter: reads public RSS feeds over HTTPS."""
from __future__ import annotations

import html
import urllib.request
import xml.etree.ElementTree as ET

from domain.entities.promotion import Promotion

USER_AGENT = "Mozilla/5.0 (compatible; radar-milhas/0.5; personal use)"


class RssClient:
    def __init__(self, timeout: int = 15, user_agent: str = USER_AGENT) -> None:
        self.timeout = timeout
        self.user_agent = user_agent

    def fetch(self, url: str) -> list[Promotion]:
        if not url.startswith("https://"):
            raise ValueError(f"Feed must use HTTPS: {url}")

        req = urllib.request.Request(url, headers={"User-Agent": self.user_agent})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310 (HTTPS checked)
            content = resp.read()

        return self.parse(content, url)

    @staticmethod
    def parse(content: bytes, source: str) -> list[Promotion]:
        root = ET.fromstring(content)
        promotions: list[Promotion] = []
        for item in root.iter("item"):
            title = html.unescape((item.findtext("title") or "").strip())
            link = (item.findtext("link") or "").strip()
            if title and link.startswith("https://"):
                date = (item.findtext("pubDate") or "").strip()
                promotions.append(Promotion(title, link, date, source))
        return promotions
