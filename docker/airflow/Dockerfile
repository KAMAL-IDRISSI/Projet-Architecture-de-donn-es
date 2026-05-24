FROM apache/airflow:2.8.1-python3.11

USER root
RUN apt-get update && apt-get install -y --no-install-recommends gcc libxml2-dev libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*
USER airflow

COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

ENV PYTHONPATH=/opt/airflow/project:/opt/airflow/project/scraper
ENV MINIO_ENDPOINT=minio:9000
ENV KAFKA_BROKER=kafka:29092
ENV WAREHOUSE_DSN=postgresql://news:news123@warehouse:5432/news_dw
