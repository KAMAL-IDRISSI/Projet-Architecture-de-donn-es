"""Registre central de toutes les sources d'actualité."""

from typing import List, Type

from akhbarona import AkhbaronaScraper
from aljazeera import AlJazeeraScraper
from barlamane import BarlamaneScraper
from base_scraper import BaseScraper
from bbc import BBCScraper
from cnn import CNNScraper
from hespress import HespressScraper
from lakom import LakomScraper
from reuters import ReutersScraper

SCRAPER_CLASSES: List[Type[BaseScraper]] = [
    HespressScraper,
    AkhbaronaScraper,
    LakomScraper,
    BarlamaneScraper,
    BBCScraper,
    CNNScraper,
    AlJazeeraScraper,
    ReutersScraper,
]


def get_all_scrapers(max_articles: int = 8) -> List[BaseScraper]:
    return [cls(max_articles=max_articles) for cls in SCRAPER_CLASSES]
