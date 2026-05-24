"""
Ingestion Kafka — batch (horaire) et streaming (événementiel).

Usage:
  python run_ingestion.py --mode stream
  python run_ingestion.py --mode batch
  python run_ingestion.py --mode batch --demo
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scraper"))

from producer import NewsProducer
from registry import get_all_scrapers

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def collect_articles(use_demo: bool = False) -> list:
    if use_demo:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scraper"))
        from demo_data import demo_articles

        return demo_articles()

    articles = []
    for scraper in get_all_scrapers(max_articles=8):
        batch = scraper.fetch_articles()
        logger.info("%s → %d articles", scraper.source_name, len(batch))
        articles.extend(batch)
    return articles


def run_stream(producer: NewsProducer, use_demo: bool) -> None:
    logger.info("=== MODE STREAM → news.stream ===")
    for article in collect_articles(use_demo):
        producer.send_stream(article)


def run_batch(producer: NewsProducer, use_demo: bool) -> None:
    logger.info("=== MODE BATCH → news.batch ===")
    articles = collect_articles(use_demo)
    logger.info("Total collecté : %d", len(articles))
    producer.send_batch(articles)


def main():
    parser = argparse.ArgumentParser(description="Ingestion Kafka")
    parser.add_argument("--mode", choices=["stream", "batch"], default="batch")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    producer = NewsProducer()
    try:
        if args.mode == "stream":
            run_stream(producer, args.demo)
        else:
            run_batch(producer, args.demo)
    finally:
        producer.close()


if __name__ == "__main__":
    main()
