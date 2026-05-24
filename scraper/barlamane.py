from rss_scraper import RssScraper


class BarlamaneScraper(RssScraper):
    def __init__(self, max_articles: int = 10):
        super().__init__(
            feed_url="https://barlamane.com/feed/",
            source="Barlamane",
            country="Maroc",
            default_category="Culture",
            max_articles=max_articles,
        )
