"""Convention de chemins du Data Lake (architecture Médaillon)."""

from datetime import datetime, timezone


def partition_date(dt: datetime | None = None) -> str:
    dt = dt or datetime.now(timezone.utc)
    return dt.strftime("%Y/%m/%d")


BRONZE_BATCH = "bronze/batch/{date}/articles.jsonl"
BRONZE_STREAM = "bronze/stream/{date}/articles.jsonl"
SILVER_BATCH = "silver/batch/{date}/articles.jsonl"
GOLD_PREFIX = "gold"


def bronze_batch_path(date_part: str | None = None) -> str:
    return BRONZE_BATCH.format(date=date_part or partition_date())


def bronze_stream_path(date_part: str | None = None) -> str:
    return BRONZE_STREAM.format(date=date_part or partition_date())


def silver_batch_path(date_part: str | None = None) -> str:
    return SILVER_BATCH.format(date=date_part or partition_date())
