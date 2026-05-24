-- Data Warehouse analytique — schéma Gold
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS analytics.dim_source (
    source_id SERIAL PRIMARY KEY,
    source_name VARCHAR(120) UNIQUE NOT NULL,
    country VARCHAR(80)
);

CREATE TABLE IF NOT EXISTS analytics.fact_articles (
    article_id VARCHAR(32) PRIMARY KEY,
    title TEXT NOT NULL,
    source_name VARCHAR(120),
    category VARCHAR(120),
    country VARCHAR(80),
    language VARCHAR(16),
    published_day DATE,
    word_count INTEGER,
    url TEXT,
    scraped_at TIMESTAMPTZ,
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analytics.agg_articles_per_day (
    day DATE PRIMARY KEY,
    article_count INTEGER NOT NULL,
    refreshed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analytics.agg_articles_per_source (
    source_name VARCHAR(120) PRIMARY KEY,
    article_count INTEGER NOT NULL,
    refreshed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analytics.agg_articles_per_theme (
    theme VARCHAR(120) PRIMARY KEY,
    article_count INTEGER NOT NULL,
    refreshed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analytics.agg_top_keywords (
    keyword VARCHAR(120),
    keyword_count INTEGER,
    refreshed_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (keyword)
);

CREATE TABLE IF NOT EXISTS analytics.data_quality_runs (
    run_id SERIAL PRIMARY KEY,
    run_at TIMESTAMPTZ DEFAULT NOW(),
    total_records INTEGER,
    failed_records INTEGER,
    completeness_score NUMERIC(5,2),
    validity_score NUMERIC(5,2),
    consistency_score NUMERIC(5,2)
);

CREATE OR REPLACE VIEW analytics.v_trends AS
SELECT
    published_day AS day,
    source_name,
    COUNT(*) AS articles
FROM analytics.fact_articles
GROUP BY published_day, source_name
ORDER BY day DESC, articles DESC;
