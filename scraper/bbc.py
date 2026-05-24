from rss_scraper import RssScraper


class BBCScraper(RssScraper):
    def __init__(self, max_articles: int = 10):
        super().__init__(
            feed_url="https://feeds.bbci.co.uk/news/rss.xml",
            source="BBC News",
            country="Royaume-Uni",
            default_category="International",
            max_articles=max_articles,
        )
