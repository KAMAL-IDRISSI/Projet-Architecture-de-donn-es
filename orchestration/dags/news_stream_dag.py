"""DAG ingestion streaming — déclenché toutes les 15 minutes."""

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_ROOT = "/opt/airflow/project"

with DAG(
    dag_id="news_stream_ingestion",
    default_args={"owner": "news-bigdata", "retries": 0},
    schedule_interval="*/15 * * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["news", "streaming"],
) as dag:
    BashOperator(
        task_id="stream_ingest",
        bash_command=f"cd {PROJECT_ROOT}/ingestion && python run_ingestion.py --mode stream",
    )
