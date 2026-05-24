# Rapport de projet — Plateforme Big Data d'analyse d'actualités

**Module :** Architecture de Données  
**Établissement :** EMSI Casablanca  
**Année universitaire :** 2025/2026  
**Filière :** IADATA  

---

## 1. Introduction

Les médias publient quotidiennement des milliers d'articles. Ce projet met en place une plateforme capable de **collecter**, **stocker**, **transformer** et **analyser** ces données afin d'identifier les tendances médiatiques, les thèmes dominants et la répartition par source.

## 2. Problématique et objectifs

### Problématique

Comment concevoir une architecture distribuée moderne intégrant ingestion, Data Lake, qualité, gouvernance et visualisation pour exploiter des flux d'actualité hétérogènes ?

### Objectifs

1. Automatiser la collecte multi-sources (Maroc + international).
2. Ingérer en **batch** (horaire) et **streaming** (événementiel).
3. Implémenter l'architecture **Médaillon** (Bronze, Silver, Gold).
4. Orchestrer les pipelines avec **Apache Airflow**.
5. Alimenter un **Data Warehouse** et des **dashboards Metabase**.
6. Garantir **qualité** et **traçabilité** des données.

## 3. Architecture technique

### 3.1 Vue globale

Le flux suit le modèle Lambda simplifié :

- **Batch** : scraping planifié → topic `news.batch` → Bronze.
- **Stream** : publication article par article → topic `news.stream` → Bronze.

Les transformations Python produisent les couches Silver (nettoyage) et Gold (agrégats). PostgreSQL sert de couche serving pour Metabase.

### 3.2 Stack technologique

| Couche | Outil |
|--------|-------|
| Collecte | Python 3.11, BeautifulSoup4, requests |
| Messaging | Apache Kafka |
| Stockage objet | MinIO (compatible S3) |
| Orchestration | Apache Airflow 2.8 |
| Entrepôt | PostgreSQL 15 |
| BI | Metabase |
| Conteneurisation | Docker Compose |

## 4. Collecte des données (Scraping)

### 4.1 Stratégie

- **Sites marocains** : parsing HTML (Hespress, Akhbarona) avec en-têtes navigateur et extraction du corps d'article.
- **Sources internationales** : flux **RSS** (BBC, CNN, Al Jazeera, Reuters) pour fiabilité et respect des formats standards.

### 4.2 Schéma article

Chaque enregistrement contient : `article_id`, `title`, `author`, `date`, `category`, `content`, `source`, `url`, `country`, `language`, `scraped_at`.

## 5. Ingestion

| Mode | Topic Kafka | Usage |
|------|-------------|-------|
| Batch | `news.batch` | Cron / DAG horaire — lot complet |
| Stream | `news.stream` | DAG 15 min — un message par article |

Le service `bronze-consumer` persiste les messages en **JSONL** partitionné par date dans MinIO.

## 6. Data Lake et architecture Médaillon

### Bronze

Données brutes telles qu'ingérées : `bronze/batch/YYYY/MM/DD/articles.jsonl`.

### Silver

Transformations :

- Suppression balises HTML
- Normalisation Unicode et espaces
- Détection de langue (`langdetect`)
- Comptage de mots et indicateur `is_valid_length`

### Gold

Tables analytiques :

- Articles par jour / source / thème / pays
- Top mots-clés (fréquence lexicale)
- Liste des tendances (titres récents)

## 7. Data Warehouse

Schéma `analytics` dans PostgreSQL :

- `fact_articles` — granularité article
- `agg_*` — agrégats pour reporting
- `data_quality_runs` — historique des contrôles
- Vue `v_trends` — tendances multi-sources

## 8. Qualité des données

Trois dimensions évaluées :

| Dimension | Règles |
|-----------|--------|
| Complétude | Titre et date obligatoires |
| Validité | Contenu minimal, source renseignée |
| Cohérence | URL valide, cohérence langue/pays |

Scores calculés en pourcentage et stockés dans MinIO + PostgreSQL.

## 9. Gouvernance

- **Catalogue** : `governance/catalog.yaml` — description des champs et couches.
- **Lignée** : `governance/lineage.md` — traçabilité source → dashboard.

## 10. Visualisation

Dashboards Metabase recommandés :

1. Tendances d'actualité (courbe articles/jour)
2. Articles par source (barres)
3. Mots-clés fréquents (nuage / barres)
4. Répartition par thème
5. Suivi qualité des données

## 11. Orchestration Airflow

DAG principal `news_medallion_pipeline` (chaque heure) :

`scrape_and_ingest_batch` → `transform_bronze_to_silver` → `run_data_quality` → `transform_silver_to_gold` → `load_data_warehouse`

## 12. Résultats et limites

### Résultats attendus

- Historisation complète dans le Data Lake.
- Indicateurs agrégés consultables en BI.
- Traçabilité et contrôles qualité documentés.

### Limites

- Certains sites peuvent bloquer le scraping (CAPTCHA, anti-bot).
- Les flux RSS peuvent changer d'URL.
- La détection de fake news nécessiterait des modèles ML non inclus dans ce MVP.

## 13. Conclusion

Le projet démontre une chaîne Big Data complète conforme au cahier des charges : scraping, ingestion dual-mode, Data Lake Médaillon, ETL, orchestration, entrepôt, qualité, gouvernance et visualisation.

## Annexes

- Instructions d'installation : `README.md`
- Requêtes SQL BI : `visualization/metabase_queries.sql`

---

*À personnaliser : noms des étudiants, captures d'écran Airflow/MinIO/Metabase, résultats de tests.*
