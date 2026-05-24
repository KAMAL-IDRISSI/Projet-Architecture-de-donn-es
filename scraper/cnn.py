from rss_scraper import RssScraper


class CNNScraper(RssScraper):
    def __init__(self, max_articles: int = 10):
        super().__init__(
            feed_url="http://rss.cnn.com/rss/edition.rss",
            source="CNN",
            country="USA",
            default_category="International",
            max_articles=max_articles,
        )
