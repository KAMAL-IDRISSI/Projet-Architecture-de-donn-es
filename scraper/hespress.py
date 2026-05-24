from __future__ import annotations

from typing import Any, Dict, List, Optional

from base_scraper import BaseScraper, normalize_article, strip_html


class HespressScraper(BaseScraper):
    source_name = "Hespress"

    HOME_URL = "https://www.hespress.com"

    def _extract_article_body(self, url: str) -> str:
        soup = self.fetch_page(url)
        if not soup:
            return ""
        content_div = soup.select_one(".article-content") or soup.find("article")
        if content_div:
            return strip_html(str(content_div))[:5000]
        paragraphs = soup.find_all("p")
        return " ".join(p.get_text(strip=True) for p in paragraphs[:12])[:5000]

    def fetch_articles(self) -> List[Dict[str, Any]]:
        soup = self.fetch_page(self.HOME_URL)
        if not soup:
            return []

        articles: List[Dict[str, Any]] = []
        seen_urls: set[str] = set()

        for link in soup.find_all("a", href=True):
            href = link["href"]
            if "/news/" not in href:
                continue
            if not href.startswith("http"):
                href = self.HOME_URL.rstrip("/") + href
            if href in seen_urls:
                continue

            title = link.get_text(strip=True)
            if len(title) < 15:
                continue

            seen_urls.add(href)
            content = self._extract_article_body(href)
            articles.append(
                normalize_article(
                    title=title,
                    source=self.source_name,
                    url=href,
                    author="Hespress",
                    category="Actualité Maroc",
                    content=content,
                    country="Maroc",
                    language="ar",
                )
            )
            if len(articles) >= self.max_articles:
                break

        return articles
