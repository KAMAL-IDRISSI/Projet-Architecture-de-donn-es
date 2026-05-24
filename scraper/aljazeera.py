from rss_scraper import RssScraper


class AlJazeeraScraper(RssScraper):
    def __init__(self, max_articles: int = 10):
        super().__init__(
            feed_url="https://www.aljazeera.com/xml/rss/all.xml",
            source="Al Jazeera",
            country="Qatar",
            default_category="International",
            max_articles=max_articles,
        )
