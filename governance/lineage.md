# Lignée des données (Data Lineage)

## Vue d'ensemble

```mermaid
flowchart LR
    subgraph Sources
        S1[Sites presse MA]
        S2[Flux RSS Intl]
    end
    subgraph Ingestion
        SC[Scrapers Python]
        K1[Kafka news.stream]
        K2[Kafka news.batch]
    end
    subgraph DataLake[MinIO Data Lake]
        B[Bronze]
        SV[Silver]
        G[Gold]
    end
    subgraph Analytics
        DW[(PostgreSQL DW)]
        MB[Metabase]
    end
    S1 --> SC
    S2 --> SC
    SC --> K1
    SC --> K2
    K1 --> B
    K2 --> B
    B --> SV
    SV --> G
    G --> DW
    DW --> MB
```

## Étapes traçables

| Étape | Composant | Entrée | Sortie | Orchestration |
|-------|-----------|--------|--------|---------------|
| 1 | `scraper/` | Sites web / RSS | Articles JSON | Airflow `scrape_and_ingest` |
| 2 | `ingestion/producer.py` | Articles | Topics Kafka | Horaire (batch) + continu (stream) |
| 3 | `ingestion/consumer_bronze.py` | Kafka | `bronze/*/*.jsonl` | Service Docker `bronze-consumer` |
| 4 | `transformation/bronze_to_silver.py` | Bronze | `silver/*/*.jsonl` | Airflow |
| 5 | `quality/run_quality.py` | Silver | `quality/*/report.json` | Airflow |
| 6 | `transformation/silver_to_gold.py` | Silver | `gold/*/*.jsonl` | Airflow |
| 7 | `warehouse/load_gold.py` | Gold + Silver | Tables PostgreSQL | Airflow |
| 8 | Metabase | PostgreSQL | Dashboards | Manuel |

## Métadonnées

- Catalogue : `governance/catalog.yaml`
- Rapports qualité : `quality/YYYY/MM/DD/report.json` + table `analytics.data_quality_runs`
