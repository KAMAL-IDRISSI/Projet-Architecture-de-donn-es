"""
Consumer Kafka → couche Bronze du Data Lake (MinIO).

Écoute news.stream (temps réel) et/ou news.batch (horaire).
"""

from __future__ import annotations

import json
import logging
import signal
import sys
from pathlib import Path

from kafka import KafkaConsumer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from datalake.minio_client import DataLakeClient
from datalake.paths import bronze_batch_path, bronze_stream_path, partition_date

from config import KAFKA_BROKER, TOPIC_BATCH, TOPIC_STREAM

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

_running = True


def _shutdown(*_):
    global _running
    _running = False


def _buffer_key(topic: str) -> str:
    date_part = partition_date()
    if topic == TOPIC_STREAM:
        return bronze_stream_path(date_part)
    return bronze_batch_path(date_part)


class BronzeConsumer:
    def __init__(self, topics: list[str]):
        self.lake = DataLakeClient()
        self.buffers: dict[str, list] = {t: [] for t in topics}
        self.consumer = KafkaConsumer(
            *topics,
            bootstrap_servers=KAFKA_BROKER,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            auto_offset_reset="earliest",
            enable_auto_commit=True,
            group_id="news-bronze-writer",
        )

    def flush_topic(self, topic: str) -> None:
        records = self.buffers.get(topic, [])
        if not records:
            return
        path = _buffer_key(topic)
        count = self.lake.put_jsonl(path, records)
        logger.info("[BRONZE] %d enregistrements → s3://%s/%s", count, self.lake.bucket, path)
        self.buffers[topic] = []

    def run(self, flush_every: int = 5) -> None:
        signal.signal(signal.SIGINT, _shutdown)
        signal.signal(signal.SIGTERM, _shutdown)
        logger.info("Écoute topics: %s", self.consumer.subscription())

        try:
            while _running:
                polled = self.consumer.poll(timeout_ms=1000, max_records=50)
                for _tp, messages in polled.items():
                    topic = _tp.topic
                    for msg in messages:
                        self.buffers[topic].append(msg.value)
                        if len(self.buffers[topic]) >= flush_every:
                            self.flush_topic(topic)
                for topic in self.buffers:
                    if self.buffers[topic]:
                        self.flush_topic(topic)
        finally:
            for topic in list(self.buffers.keys()):
                self.flush_topic(topic)
            self.consumer.close()


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--topics",
        nargs="+",
        default=[TOPIC_STREAM, TOPIC_BATCH],
        help="Topics Kafka à consommer",
    )
    args = parser.parse_args()
    BronzeConsumer(args.topics).run()


if __name__ == "__main__":
    main()
