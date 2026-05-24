"""Données de démonstration si le réseau ou les sites bloquent le scraping."""

from base_scraper import normalize_article


def demo_articles():
    return [
        normalize_article(
            title="Le Maroc accélère sa transition énergétique",
            source="Hespress",
            url="https://www.hespress.com/demo/1",
            author="Rédaction",
            date="Mon, 18 May 2026 10:00:00 GMT",
            category="Économie",
            content="Le pays investit massivement dans les énergies renouvelables pour atteindre ses objectifs 2030.",
            country="Maroc",
            language="fr",
        ),
        normalize_article(
            title="Sommet international sur le climat",
            source="BBC News",
            url="https://www.bbc.com/news/demo/2",
            author="BBC",
            date="Mon, 18 May 2026 09:30:00 GMT",
            category="Environment",
            content="World leaders gather to discuss carbon reduction targets and green finance.",
            country="Royaume-Uni",
            language="en",
        ),
        normalize_article(
            title="Marchés européens en hausse",
            source="Reuters",
            url="https://www.reuters.com/demo/3",
            author="Reuters Staff",
            date="Mon, 18 May 2026 08:15:00 GMT",
            category="Business",
            content="European stocks rose amid positive earnings reports from major technology firms.",
            country="International",
            language="en",
        ),
        normalize_article(
            title="Innovation IA dans les rédactions",
            source="CNN",
            url="https://www.cnn.com/demo/4",
            author="CNN",
            date="Sun, 17 May 2026 22:00:00 GMT",
            category="Tech",
            content="Newsrooms experiment with generative AI tools while debating editorial standards.",
            country="USA",
            language="en",
        ),
    ]
