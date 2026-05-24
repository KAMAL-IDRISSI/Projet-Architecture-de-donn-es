"""Charge Silver + Gold (MinIO) vers PostgreSQL."""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from datalake.minio_client import DataLakeClient
from datalake.paths import partition_date, silver_batch_path
from transformation.utils import parse_published_day

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DW_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://news:news123@localhost:5433/news_dw")


def connect():
    return psycopg2.connect(DW_DSN)


def load_silver_facts(conn, silver: list) -> None:
    if not silver:
        return
    cur = conn.cursor()
    rows = []
    for article in silver:
        day_raw = article.get("date") or article.get("scraped_at") or ""
        published_day = parse_published_day(day_raw)
        rows.append(
            (
                article.get("article_id"),
                article.get("title"),
                article.get("source"),
                article.get("category"),
                article.get("country"),
                article.get("language_detected"),
                published_day,
                article.get("word_count", 0),
                article.get("url"),
                article.get("scraped_at"),
            )
        )
    execute_values(
        cur,
        """
        INSERT INTO analytics.fact_articles
        (article_id, title, source_name, category, country, language,
         published_day, word_count, url, scraped_at)
        VALUES %s
        ON CONFLICT (article_id) DO UPDATE SET
            title = EXCLUDED.title,
            word_count = EXCLUDED.word_count,
            loaded_at = NOW()
        """,
        rows,
    )
    conn.commit()
    cur.close()
    logger.info("fact_articles : %d lignes", len(rows))


def load_aggregates(conn, gold: dict) -> None:
    cur = conn.cursor()

    for row in gold.get("articles_per_day", []):
        cur.execute(
            """
            INSERT INTO analytics.agg_articles_per_day (day, article_count, refreshed_at)
            VALUES (%s::date, %s, NOW())
            ON CONFLICT (day) DO UPDATE SET
                article_count = EXCLUDED.article_count,
                refreshed_at = NOW()
            """,
            (row["day"], row["article_count"]),
        )

    for row in gold.get("articles_per_source", []):
        cur.execute(
            """
            INSERT INTO analytics.agg_articles_per_source (source_name, article_count, refreshed_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (source_name) DO UPDATE SET
                article_count = EXCLUDED.article_count,
                refreshed_at = NOW()
            """,
            (row["source"], row["article_count"]),
        )

    for row in gold.get("articles_per_theme", []):
        cur.execute(
            """
            INSERT INTO analytics.agg_articles_per_theme (theme, article_count, refreshed_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (theme) DO UPDATE SET
                article_count = EXCLUDED.article_count,
                refreshed_at = NOW()
            """,
            (row["theme"], row["article_count"]),
        )

    for row in gold.get("top_keywords", []):
        cur.execute(
            """
            INSERT INTO analytics.agg_top_keywords (keyword, keyword_count, refreshed_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (keyword) DO UPDATE SET
                keyword_count = EXCLUDED.keyword_count,
                refreshed_at = NOW()
            """,
            (row["keyword"], row["count"]),
        )

    conn.commit()
    cur.close()


def run() -> None:
    lake = DataLakeClient()
    date_part = partition_date()
    silver = lake.get_jsonl(silver_batch_path(date_part))
    gold = {
        "articles_per_day": lake.get_jsonl(f"gold/{date_part}/articles_per_day.jsonl"),
        "articles_per_source": lake.get_jsonl(f"gold/{date_part}/articles_per_source.jsonl"),
        "articles_per_theme": lake.get_jsonl(f"gold/{date_part}/articles_per_theme.jsonl"),
        "top_keywords": lake.get_jsonl(f"gold/{date_part}/top_keywords.jsonl"),
    }

    conn = connect()
    try:
        load_silver_facts(conn, silver)
        load_aggregates(conn, gold)
    finally:
        conn.close()
    logger.info("Data Warehouse mis à jour.")


if __name__ == "__main__":
    run()
