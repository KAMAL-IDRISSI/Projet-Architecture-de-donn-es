import os

KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
TOPIC_STREAM = os.getenv("KAFKA_TOPIC_STREAM", "news.stream")
TOPIC_BATCH = os.getenv("KAFKA_TOPIC_BATCH", "news.batch")

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "admin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "password123")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "news-lake")
MINIO_SECURE = os.getenv("MINIO_SECURE", "false").lower() == "true"
