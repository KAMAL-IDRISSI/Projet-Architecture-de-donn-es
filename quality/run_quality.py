"""Exécute les contrôles qualité sur la couche Silver et persiste le rapport."""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

import psycopg2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from datalake.minio_client import DataLakeClient
from datalake.paths import partition_date, silver_batch_path
from quality.checks import run_quality_checks

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DW_DSN = os.getenv("WAREHOUSE_DSN", "postgresql://news:news123@localhost:5433/news_dw")


def persist_report(report: dict) -> None:
    try:
        conn = psycopg2.connect(DW_DSN)
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO analytics.data_quality_runs
            (total_records, failed_records, completeness_score, validity_score, consistency_score)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                report["total"],
                report["failed"],
                report["completeness_score"],
                report["validity_score"],
                report["consistency_score"],
            ),
        )
        conn.commit()
        conn.close()
    except Exception as exc:
        logger.warning("Impossible d'écrire le rapport DW : %s", exc)


def run() -> dict:
    lake = DataLakeClient()
    silver = lake.get_jsonl(silver_batch_path(partition_date()))
    report = run_quality_checks(silver).to_dict()
    lake.put_json(f"quality/{partition_date()}/report.json", report)
    persist_report(report)
    logger.info(
        "Qualité — total=%s failed=%s complétude=%s%%",
        report["total"],
        report["failed"],
        report["completeness_score"],
    )
    return report


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
