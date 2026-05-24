from rss_scraper import RssScraper


class LakomScraper(RssScraper):
    """Lakom — flux RSS si disponible, sinon page d'accueil via parent."""

    def __init__(self, max_articles: int = 10):
        super().__init__(
            feed_url="https://lakome2.com/feed/",
            source="Lakom",
            country="Maroc",
            default_category="Société",
            max_articles=max_articles,
        )
