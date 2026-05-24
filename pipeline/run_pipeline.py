"""
Pipeline E2E local (sans Airflow) — démo et tests.

  python pipeline/run_pipeline.py --demo
"""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scraper"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def _run_scrape_to_bronze(demo: bool) -> list:
    from datalake.minio_client import DataLakeClient
    from datalake.paths import bronze_batch_path, partition_date

    if demo:
        from demo_data import demo_articles

        articles = demo_articles()
    else:
        from registry import get_all_scrapers

        articles = []
        for scraper in get_all_scrapers(max_articles=5):
            articles.extend(scraper.fetch_articles())

    lake = DataLakeClient()
    path = bronze_batch_path(partition_date())
    lake.put_jsonl(path, articles)
    logger.info("Bronze direct : %d articles → %s", len(articles), path)
    return articles


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    _run_scrape_to_bronze(args.demo)

    from transformation import bronze_to_silver, silver_to_gold

    bronze_to_silver.run()
    silver_to_gold.run()

    subprocess.run([sys.executable, str(ROOT / "quality" / "run_quality.py")], check=False)
    subprocess.run([sys.executable, str(ROOT / "warehouse" / "load_gold.py")], check=False)
    logger.info("Pipeline terminé.")


if __name__ == "__main__":
    main()
