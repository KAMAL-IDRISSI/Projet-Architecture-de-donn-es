from rss_scraper import RssScraper


class ReutersScraper(RssScraper):
    def __init__(self, max_articles: int = 10):
        super().__init__(
            feed_url="https://www.reutersagency.com/feed/",
            source="Reuters",
            country="International",
            default_category="Business",
            max_articles=max_articles,
        )
