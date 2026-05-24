# News Big Data Platform

Plateforme Big Data de collecte, stockage, transformation et analyse d'articles de presse (sources marocaines et internationales).

**Filière IADATA — EMSI Casablanca — 2025/2026**

## Architecture

```
Sites presse / RSS
       ↓
  Scrapers (Python)
       ↓
  Kafka (batch + stream)
       ↓
  Data Lake MinIO — Médaillon Bronze / Silver / Gold
       ↓
  PostgreSQL (Data Warehouse)
       ↓
  Metabase (dashboards)
```

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| Scraping | Python, BeautifulSoup, RSS | Collecte automatique |
| Ingestion | Kafka | Batch horaire + streaming événementiel |
| Data Lake | MinIO (S3) | Historique brut et couches Médaillon |
| Transformation | Python | ETL Bronze → Silver → Gold |
| Orchestration | Apache Airflow | Planification pipelines |
| Data Warehouse | PostgreSQL | Tables analytiques |
| Visualisation | Metabase | Tendances, sources, mots-clés |
| Qualité | `quality/checks.py` | Complétude, validité, cohérence |
| Gouvernance | `governance/` | Catalogue YAML + lignée |

## Sources configurées

| Source | Type | Pays |
|--------|------|------|
| Hespress | HTML | Maroc |
| Akhbarona | HTML | Maroc |
| Lakom | RSS | Maroc |
| Barlamane | RSS | Maroc |
| BBC News | RSS | UK |
| CNN | RSS | USA |
| Al Jazeera | RSS | Qatar |
| Reuters | RSS | International |

## Prérequis

- Docker Desktop + Docker Compose
- Python 3.11+ (exécution locale optionnelle)

## Démarrage rapide (Docker)

```bash
# 1. Cloner / ouvrir le projet
cd news-bigdata

# 2. Lancer l'infrastructure
docker compose up -d

# 3. Attendre ~2 min puis exécuter un pipeline de démo
docker compose run --rm pipeline

# 4. Interfaces
# Airflow  → http://localhost:8080  (admin / admin)
# MinIO    → http://localhost:9001  (admin / password123)
# Metabase → http://localhost:3000
```

### Connexion Metabase au Data Warehouse

1. Ouvrir http://localhost:3000 et créer un compte admin.
2. Ajouter une base **PostgreSQL** :
   - Host : `warehouse` (depuis Docker) ou `host.docker.internal` / `localhost` depuis l'hôte
   - Port : `5432` (conteneur) ou `5433` (hôte)
   - Database : `news_dw`
   - User / Password : `news` / `news123`
3. Importer les requêtes de `visualization/metabase_queries.sql`.

## Exécution locale (sans tout Docker)

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Scraping seul
cd scraper
python run_scrapers.py --demo

# Pipeline complet (MinIO + PostgreSQL requis)
python pipeline/run_pipeline.py --demo
```

Variables : copier `.env.example` vers `.env`.

## Ingestion Kafka

```bash
# Batch (planifié chaque heure via Airflow)
cd ingestion
python run_ingestion.py --mode batch

# Streaming (article par article)
python run_ingestion.py --mode stream

# Consumer → Bronze MinIO
python consumer_bronze.py
```

## DAGs Airflow

| DAG | Planification | Description |
|-----|---------------|-------------|
| `news_medallion_pipeline` | `0 * * * *` | Scrape batch → Silver → Qualité → Gold → DW |
| `news_stream_ingestion` | `*/15 * * * *` | Ingestion streaming |

## Structure du projet

```
news-bigdata/
├── scraper/           # Collecte web
├── ingestion/         # Kafka producer + consumer Bronze
├── datalake/          # Client MinIO + chemins Médaillon
├── transformation/    # Bronze→Silver→Gold
├── warehouse/         # Schéma + chargement PostgreSQL
├── quality/           # Contrôles qualité
├── governance/        # Catalogue + lignée
├── orchestration/dags/# Airflow
├── visualization/     # Requêtes Metabase
├── pipeline/          # Script E2E
├── docker/            # Dockerfiles
├── docs/              # Rapport + présentation
└── docker-compose.yml
```

## Livrables

| Livrable | Emplacement |
|----------|-------------|
| Code source | Ce dépôt |
| Docker | `docker-compose.yml`, `docker/` |
| Rapport | `docs/RAPPORT.md` |
| Présentation | `docs/PRESENTATION.md` |
| README | Ce fichier |

## Auteurs

Projet académique — à compléter avec les noms des membres du groupe.

## Licence

Usage académique EMSI.
