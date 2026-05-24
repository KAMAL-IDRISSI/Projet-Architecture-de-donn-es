-- Requêtes pour dashboards Metabase (connexion PostgreSQL news_dw)

-- 1. Tendances d'actualité (articles par jour)
SELECT day, article_count
FROM analytics.agg_articles_per_day
ORDER BY day DESC;

-- 2. Nombre d'articles par source
SELECT source_name, article_count
FROM analytics.agg_articles_per_source
ORDER BY article_count DESC;

-- 3. Mots-clés les plus fréquents
SELECT keyword, keyword_count
FROM analytics.agg_top_keywords
ORDER BY keyword_count DESC
LIMIT 20;

-- 4. Articles par thème
SELECT theme, article_count
FROM analytics.agg_articles_per_theme
ORDER BY article_count DESC;

-- 5. Vue tendances multi-sources
SELECT * FROM analytics.v_trends;

-- 6. Historique qualité des données
SELECT run_at, total_records, failed_records,
       completeness_score, validity_score, consistency_score
FROM analytics.data_quality_runs
ORDER BY run_at DESC;
