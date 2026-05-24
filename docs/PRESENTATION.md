# Présentation — News Big Data Platform

> Support pour slides (10–15 min). Une slide ≈ une section.

---

## Slide 1 — Titre

**Plateforme Big Data d'analyse d'actualités**  
EMSI Casablanca — IADATA — 2025/2026  
*Noms du groupe*

---

## Slide 2 — Contexte

- Milliers d'articles publiés chaque jour
- Enjeux : tendances, thèmes dominants, suivi temps réel
- Objectif du projet : pipeline automatisé de bout en bout

---

## Slide 3 — Cahier des charges

- Scraping multi-sources (MA + international)
- Ingestion batch + streaming
- Data Lake + Médaillon Bronze/Silver/Gold
- Airflow, DW PostgreSQL, Metabase
- Qualité & gouvernance

---

## Slide 4 — Architecture globale

*(Insérer diagramme de `governance/lineage.md`)*

Sources → Kafka → MinIO → Transformations → PostgreSQL → Metabase

---

## Slide 5 — Collecte

- Python + BeautifulSoup / RSS
- 8 sources : Hespress, Akhbarona, Lakom, Barlamane, BBC, CNN, Al Jazeera, Reuters
- Schéma unifié avec `article_id` hash

---

## Slide 6 — Ingestion

| Batch | Stream |
|-------|--------|
| Toutes les heures | Toutes les 15 min |
| Topic `news.batch` | Topic `news.stream` |
| Volume élevé | Latence faible |

Consumer → couche **Bronze** MinIO

---

## Slide 7 — Data Lake Médaillon

| Couche | Contenu |
|--------|---------|
| Bronze | JSON brut |
| Silver | Texte nettoyé, langue |
| Gold | Agrégats analytiques |

Stockage : **MinIO** (compatible S3)

---

## Slide 8 — Transformations

- Suppression HTML
- Normalisation texte
- `langdetect` pour la langue
- Agrégations : jour, source, thème, mots-clés

---

## Slide 9 — Data Warehouse

PostgreSQL — schéma `analytics` :

- Faits : `fact_articles`
- Agrégats : `agg_articles_per_*`
- Qualité : `data_quality_runs`

---

## Slide 10 — Qualité des données

- **Complétude** : titre, date
- **Validité** : longueur contenu, source
- **Cohérence** : URL, langue/pays

Scores % + rapport JSON

---

## Slide 11 — Gouvernance

- Catalogue YAML (`governance/catalog.yaml`)
- Lignée documentée
- Traçabilité pipeline → dashboard

---

## Slide 12 — Orchestration Airflow

DAG `news_medallion_pipeline` — planification horaire  
5 tâches enchaînées : scrape → silver → qualité → gold → DW

*Capture écran Graph Airflow*

---

## Slide 13 — Visualisation Metabase

Dashboards :

1. Tendances par jour
2. Articles par source
3. Top mots-clés
4. Thèmes dominants

*Captures dashboards*

---

## Slide 14 — Démo live

```bash
docker compose up -d
docker compose run --rm pipeline
```

MinIO console / Airflow / Metabase

---

## Slide 15 — Conclusion & perspectives

- Pipeline Big Data complet et conteneurisé
- Perspectives : Spark à grande échelle, NLP fake news, API REST

**Merci — Questions ?**
