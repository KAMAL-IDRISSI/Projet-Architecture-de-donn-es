from __future__ import annotations

from typing import Any, Dict, List

from base_scraper import BaseScraper, normalize_article, strip_html


class AkhbaronaScraper(BaseScraper):
    source_name = "Akhbarona"
    HOME_URL = "https://www.akhbarona.com"

    def fetch_articles(self) -> List[Dict[str, Any]]:
        soup = self.fetch_page(self.HOME_URL)
        if not soup:
            return []

        articles: List[Dict[str, Any]] = []
        seen: set[str] = set()

        for heading in soup.find_all(["h2", "h3"]):
            link = heading.find("a", href=True) or heading.find_parent("a", href=True)
            if not link:
                continue
            href = link["href"]
            if not href.startswith("http"):
                href = self.HOME_URL.rstrip("/") + "/" + href.lstrip("/")
            if href in seen:
                continue

            title = heading.get_text(strip=True) or link.get_text(strip=True)
            if len(title) < 12:
                continue

            seen.add(href)
            detail = self.fetch_page(href)
            content = ""
            if detail:
                body = detail.find("div", class_=lambda c: c and "content" in c.lower()) or detail.find(
                    "article"
                )
                content = strip_html(str(body)) if body else ""

            articles.append(
                normalize_article(
                    title=title,
                    source=self.source_name,
                    url=href,
                    author="Akhbarona",
                    category="Maroc",
                    content=content[:5000],
                    country="Maroc",
                    language="ar",
                )
            )
            if len(articles) >= self.max_articles:
                break

        return articles
