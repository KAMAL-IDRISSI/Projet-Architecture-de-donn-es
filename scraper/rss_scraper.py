"""Scraper générique basé sur les flux RSS (sources internationales fiables)."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from base_scraper import BaseScraper, normalize_article, strip_html


class RssScraper(BaseScraper):
    """Parse un flux RSS/Atom et normalise les articles."""

    def __init__(
        self,
        feed_url: str,
        source: str,
        country: str = "",
        default_category: str = "News",
        max_articles: int = 10,
    ):
        super().__init__(max_articles=max_articles)
        self.feed_url = feed_url
        self.source_name = source
        self.country = country
        self.default_category = default_category

    def _text(self, node: Optional[ET.Element], default: str = "") -> str:
        if node is None or node.text is None:
            return default
        return node.text.strip()

    def _find_items(self, root: ET.Element) -> List[ET.Element]:
        channel = root.find("channel")
        if channel is not None:
            return channel.findall("item")[: self.max_articles]
        atom_ns = {"atom": "http://www.w3.org/2005/Atom"}
        entries = root.findall("atom:entry", atom_ns)
        if entries:
            return entries[: self.max_articles]
        return root.findall("item")[: self.max_articles]

    def _parse_item(self, item: ET.Element) -> Optional[Dict[str, Any]]:
        title = self._text(item.find("title"))
        if not title:
            return None

        link = ""
        link_node = item.find("link")
        if link_node is not None:
            link = link_node.get("href") or self._text(link_node)
        if not link:
            guid = item.find("guid")
            link = self._text(guid)

        author = self._text(item.find("author")) or self._text(item.find("{*}creator"))
        pub_date = (
            self._text(item.find("pubDate"))
            or self._text(item.find("{*}published"))
            or self._text(item.find("{*}updated"))
        )
        category = self._text(item.find("category")) or self.default_category

        description = self._text(item.find("description"))
        content_node = item.find("{*}encoded") or item.find("content")
        raw_content = self._text(content_node) if content_node is not None else description
        content = strip_html(raw_content) or description

        domain = urlparse(link).netloc if link else ""
        return normalize_article(
            title=title,
            source=self.source_name,
            url=link or self.feed_url,
            author=author or domain or self.source_name,
            date=pub_date,
            category=category,
            content=content[:5000],
            country=self.country,
        )

    def fetch_articles(self) -> List[Dict[str, Any]]:
        try:
            response = self.session.get(self.feed_url, timeout=self.timeout)
            response.raise_for_status()
            root = ET.fromstring(response.content)
        except Exception as exc:
            import logging

            logging.getLogger(__name__).warning(
                "[%s] Flux RSS indisponible : %s", self.source_name, exc
            )
            return []

        articles: List[Dict[str, Any]] = []
        for item in self._find_items(root):
            parsed = self._parse_item(item)
            if parsed:
                articles.append(parsed)
        return articles
