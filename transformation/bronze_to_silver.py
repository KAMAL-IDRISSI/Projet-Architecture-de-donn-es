"""Bronze → Silver : nettoyage, normalisation, détection de langue."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from datalake.minio_client import DataLakeClient
from datalake.paths import partition_date, silver_batch_path
from transformation.utils import detect_language, normalize_text, remove_html

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def to_silver_record(raw: Dict[str, Any]) -> Dict[str, Any]:
    title = (raw.get("title") or "").strip()
    content_raw = raw.get("content") or ""
    content_clean = normalize_text(remove_html(content_raw))
    title_clean = normalize_text(title)
    lang_hint = raw.get("language") or ""
    language = detect_language(content_raw or title, fallback=lang_hint)

    word_count = len(content_clean.split())
    return {
        **raw,
        "title_clean": title_clean,
        "content_clean": content_clean,
        "language_detected": language,
        "word_count": word_count,
        "is_valid_length": word_count >= 20,
        "silver_processed_at": raw.get("scraped_at"),
    }


def transform_bronze_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [to_silver_record(r) for r in records]


def load_latest_bronze(lake: DataLakeClient) -> List[Dict[str, Any]]:
    date_part = partition_date()
    candidates = [
        f"bronze/batch/{date_part}/articles.jsonl",
        f"bronze/stream/{date_part}/articles.jsonl",
    ]
    merged: List[Dict[str, Any]] = []
    seen_ids: set[str] = set()
    for path in candidates:
        for row in lake.get_jsonl(path):
            aid = row.get("article_id") or row.get("url", "")
            if aid in seen_ids:
                continue
            seen_ids.add(aid)
            merged.append(row)
    return merged


def run() -> int:
    lake = DataLakeClient()
    bronze = load_latest_bronze(lake)
    if not bronze:
        logger.warning("Aucune donnée Bronze pour aujourd'hui.")
        return 0

    silver = transform_bronze_records(bronze)
    path = silver_batch_path(partition_date())
    lake.put_jsonl(path, silver)
    logger.info("Silver écrit : %d articles → %s", len(silver), path)
    return len(silver)


if __name__ == "__main__":
    run()
