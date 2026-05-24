"""Client MinIO / S3 pour le Data Lake."""

from __future__ import annotations

import io
import json
import os
from typing import Any, Dict, Iterable, List

from minio import Minio
from minio.error import S3Error


class DataLakeClient:
    def __init__(
        self,
        endpoint: str | None = None,
        access_key: str | None = None,
        secret_key: str | None = None,
        bucket: str | None = None,
        secure: bool | None = None,
    ):
        self.endpoint = endpoint or os.getenv("MINIO_ENDPOINT", "localhost:9000")
        self.access_key = access_key or os.getenv("MINIO_ACCESS_KEY", "admin")
        self.secret_key = secret_key or os.getenv("MINIO_SECRET_KEY", "password123")
        self.bucket = bucket or os.getenv("MINIO_BUCKET", "news-lake")
        secure_env = os.getenv("MINIO_SECURE", "false").lower() == "true"
        self.secure = secure if secure is not None else secure_env

        self.client = Minio(
            self.endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.secure,
        )
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def put_jsonl(self, object_name: str, records: Iterable[Dict[str, Any]]) -> int:
        lines = [json.dumps(r, ensure_ascii=False) for r in records]
        payload = ("\n".join(lines) + ("\n" if lines else "")).encode("utf-8")
        data = io.BytesIO(payload)
        self.client.put_object(
            self.bucket,
            object_name,
            data,
            length=len(payload),
            content_type="application/x-ndjson",
        )
        return len(lines)

    def put_json(self, object_name: str, data: Any) -> None:
        payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        stream = io.BytesIO(payload)
        self.client.put_object(
            self.bucket,
            object_name,
            stream,
            length=len(payload),
            content_type="application/json",
        )

    def get_jsonl(self, object_name: str) -> List[Dict[str, Any]]:
        try:
            response = self.client.get_object(self.bucket, object_name)
        except S3Error:
            return []
        try:
            text = response.read().decode("utf-8")
        finally:
            response.close()
            response.release_conn()

        records: List[Dict[str, Any]] = []
        for line in text.splitlines():
            line = line.strip()
            if line:
                records.append(json.loads(line))
        return records

    def list_objects(self, prefix: str) -> List[str]:
        return [obj.object_name for obj in self.client.list_objects(self.bucket, prefix=prefix, recursive=True)]
