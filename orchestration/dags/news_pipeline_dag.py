"""
DAG Airflow — pipeline actualités (batch horaire).

Étapes : scrape → ingestion batch → bronze→silver → qualité → gold → warehouse
"""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "news-bigdata",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

PROJECT_ROOT = "/opt/airflow/project"

with DAG(
    dag_id="news_medallion_pipeline",
    default_args=default_args,
    description="Collecte, transformation Médaillon et chargement DW",
    schedule_interval="0 * * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["news", "medallion", "bigdata"],
) as dag:

    scrape_ingest = BashOperator(
        task_id="scrape_and_ingest_batch",
        bash_command=f"cd {PROJECT_ROOT}/ingestion && python run_ingestion.py --mode batch",
    )

    bronze_to_silver = BashOperator(
        task_id="transform_bronze_to_silver",
        bash_command=f"cd {PROJECT_ROOT} && python transformation/bronze_to_silver.py",
    )

    data_quality = BashOperator(
        task_id="run_data_quality",
        bash_command=f"cd {PROJECT_ROOT} && python quality/run_quality.py",
    )

    silver_to_gold = BashOperator(
        task_id="transform_silver_to_gold",
        bash_command=f"cd {PROJECT_ROOT} && python transformation/silver_to_gold.py",
    )

    load_warehouse = BashOperator(
        task_id="load_data_warehouse",
        bash_command=f"cd {PROJECT_ROOT} && python warehouse/load_gold.py",
    )

    scrape_ingest >> bronze_to_silver >> data_quality >> silver_to_gold >> load_warehouse
