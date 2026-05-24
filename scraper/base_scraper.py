"""Classe de base et utilitaires communs pour tous les scrapers."""

from __future__ import annotations

import hashlib
import logging
import re
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8,ar;q=0.7",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def article_id(url: str, title: str) -> str:
    raw = f"{url}|{title}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def normalize_article(
    *,
    title: str,
    source: str,
    url: str = "",
    author: str = "Unknown",
    date: str = "",
    category: str = "",
    content: str = "",
    country: str = "",
    language: str = "",
) -> Dict[str, Any]:
    return {
        "article_id": article_id(url or title, title),
        "title": (title or "").strip(),
        "author": (author or "Unknown").strip(),
        "date": (date or "").strip(),
        "category": (category or "General").strip(),
        "content": (content or "").strip(),
        "source": source.strip(),
        "url": (url or "").strip(),
        "country": country.strip(),
        "language": language.strip(),
        "scraped_at": utc_now_iso(),
    }


def strip_html(html: str) -> str:
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(separator=" ", strip=True)
    return re.sub(r"\s+", " ", text).strip()


class BaseScraper(ABC):
    """Interface commune : chaque source implémente fetch_articles()."""

    source_name: str = "Unknown"
    timeout: int = 20

    def __init__(self, max_articles: int = 10):
        self.max_articles = max_articles
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)

    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return BeautifulSoup(response.text, "lxml")
        except requests.RequestException as exc:
            logger.warning("[%s] Impossible de charger %s : %s", self.source_name, url, exc)
            return None

    @abstractmethod
    def fetch_articles(self) -> List[Dict[str, Any]]:
        pass
