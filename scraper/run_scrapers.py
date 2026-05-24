"""
Point d'entrée scraping — exporte les articles en JSON.

Usage:
  python run_scrapers.py
  python run_scrapers.py --demo
  python run_scrapers.py --output ../data/bronze/manual/articles.json
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from registry import get_all_scrapers

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def collect_articles(use_demo: bool = False, max_per_source: int = 8) -> list:
    if use_demo:
        from demo_data import demo_articles

        return demo_articles()

    all_articles = []
    for scraper in get_all_scrapers(max_articles=max_per_source):
        logger.info("Scraping %s ...", scraper.source_name)
        articles = scraper.fetch_articles()
        logger.info("  → %d articles", len(articles))
        all_articles.extend(articles)
    return all_articles


def main():
    parser = argparse.ArgumentParser(description="Collecte d'articles de presse")
    parser.add_argument("--demo", action="store_true", help="Utiliser des données fictives")
    parser.add_argument("--max", type=int, default=8, help="Articles max par source")
    parser.add_argument("--output", type=str, default="", help="Fichier JSON de sortie")
    args = parser.parse_args()

    articles = collect_articles(use_demo=args.demo, max_per_source=args.max)
    logger.info("Total: %d articles", len(articles))

    payload = json.dumps(articles, ensure_ascii=False, indent=2)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload, encoding="utf-8")
        logger.info("Écrit dans %s", out)
    else:
        print(payload)

    return 0 if articles else 1


if __name__ == "__main__":
    sys.exit(main())
