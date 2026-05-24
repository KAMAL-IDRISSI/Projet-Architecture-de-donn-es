"""Silver → Gold : tables analytiques agrégées."""

from __future__ import annotations

import logging
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from datalake.minio_client import DataLakeClient
from datalake.paths import partition_date, silver_batch_path
from transformation.utils import top_keywords

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _parse_day(article: Dict[str, Any]) -> str:
    from transformation.utils import parse_published_day

    raw = article.get("date") or article.get("scraped_at") or ""
    return parse_published_day(raw) or datetime.now(timezone.utc).strftime("%Y-%m-%d")


def build_gold_tables(silver: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_day: Dict[str, int] = defaultdict(int)
    by_source: Dict[str, int] = defaultdict(int)
    by_theme: Dict[str, int] = defaultdict(int)
    by_country: Dict[str, int] = defaultdict(int)
    trends: List[Dict[str, Any]] = []

    for article in silver:
        day = _parse_day(article)
        source = article.get("source", "Unknown")
        theme = article.get("category", "General") or "General"
        country = article.get("country", "Unknown") or "Unknown"

        by_day[day] += 1
        by_source[source] += 1
        by_theme[theme] += 1
        by_country[country] += 1

        trends.append(
            {
                "day": day,
                "source": source,
                "title": article.get("title", ""),
                "category": theme,
                "language": article.get("language_detected", ""),
                "url": article.get("url", ""),
            }
        )

    return {
        "articles_per_day": [{"day": k, "article_count": v} for k, v in sorted(by_day.items())],
        "articles_per_source": [{"source": k, "article_count": v} for k, v in sorted(by_source.items(), key=lambda x: -x[1])],
        "articles_per_theme": [{"theme": k, "article_count": v} for k, v in sorted(by_theme.items(), key=lambda x: -x[1])],
        "articles_per_country": [{"country": k, "article_count": v} for k, v in sorted(by_country.items(), key=lambda x: -x[1])],
        "top_keywords": top_keywords(silver, limit=30),
        "news_trends": trends[:200],
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def run() -> Dict[str, Any]:
    lake = DataLakeClient()
    silver_path = silver_batch_path(partition_date())
    silver = lake.get_jsonl(silver_path)
    if not silver:
        logger.warning("Silver vide : %s", silver_path)
        return {}

    gold = build_gold_tables(silver)
    date_part = partition_date()
    for name, payload in gold.items():
        if isinstance(payload, list):
            lake.put_jsonl(f"gold/{date_part}/{name}.jsonl", payload)
        else:
            lake.put_json(f"gold/{date_part}/{name}.json", payload)

    lake.put_json(f"gold/{date_part}/manifest.json", {"tables": list(gold.keys()), "generated_at": gold.get("generated_at")})
    logger.info("Gold généré : %d tables", len(gold))
    return gold


if __name__ == "__main__":
    run()
