"""Utilitaires de transformation Silver / Gold."""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup

try:
    from langdetect import detect, LangDetectException
except ImportError:  # pragma: no cover
    detect = None
    LangDetectException = Exception

def parse_published_day(raw: str) -> Optional[str]:
    """Normalise une date article vers YYYY-MM-DD."""
    if not raw:
        return None
    text = raw.strip()
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        try:
            datetime.strptime(text[:10], "%Y-%m-%d")
            return text[:10]
        except ValueError:
            pass
    try:
        return parsedate_to_datetime(text).strftime("%Y-%m-%d")
    except Exception:
        pass
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except Exception:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")


STOPWORDS = {
    "le", "la", "les", "de", "du", "des", "un", "une", "et", "en", "à", "au", "aux",
    "the", "a", "an", "of", "in", "on", "for", "to", "and", "is", "are", "was", "with",
    "من", "في", "على", "إلى", "عن", "هذا", "هذه",
}


def remove_html(text: str) -> str:
    if not text or "<" not in text:
        return text or ""
    soup = BeautifulSoup(text, "lxml")
    return soup.get_text(separator=" ", strip=True)


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = remove_html(text)
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def detect_language(text: str, fallback: str = "") -> str:
    sample = (text or "")[:800]
    if not sample or detect is None:
        return fallback or "unknown"
    try:
        return detect(sample)
    except LangDetectException:
        return fallback or "unknown"


def word_tokens(text: str) -> List[str]:
    words = re.findall(r"[\w\u0600-\u06FF]+", normalize_text(text), flags=re.UNICODE)
    return [w for w in words if len(w) > 2 and w not in STOPWORDS]


def top_keywords(articles: List[Dict[str, Any]], limit: int = 20) -> List[Dict[str, Any]]:
    counter: Counter[str] = Counter()
    for article in articles:
        counter.update(word_tokens(article.get("content_clean", "") or article.get("title", "")))
    return [{"keyword": k, "count": v} for k, v in counter.most_common(limit)]
