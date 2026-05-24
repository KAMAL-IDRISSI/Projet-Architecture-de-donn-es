"""
Contrôles qualité des données — complétude, cohérence, validité.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class QualityIssue:
    rule: str
    dimension: str
    article_id: str
    message: str


@dataclass
class QualityReport:
    total: int = 0
    passed: int = 0
    failed: int = 0
    completeness_score: float = 0.0
    validity_score: float = 0.0
    consistency_score: float = 0.0
    issues: List[QualityIssue] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "completeness_score": round(self.completeness_score, 2),
            "validity_score": round(self.validity_score, 2),
            "consistency_score": round(self.consistency_score, 2),
            "issues": [issue.__dict__ for issue in self.issues],
        }


def _add(issues: list, rule: str, dimension: str, article: dict, message: str) -> None:
    issues.append(
        QualityIssue(
            rule=rule,
            dimension=dimension,
            article_id=article.get("article_id", "unknown"),
            message=message,
        )
    )


def run_quality_checks(articles: List[Dict[str, Any]]) -> QualityReport:
    report = QualityReport(total=len(articles))
    completeness_fail = validity_fail = consistency_fail = 0

    for article in articles:
        failed = False

        # Complétude
        if not (article.get("title") or "").strip():
            _add(report.issues, "missing_title", "completeness", article, "Article sans titre")
            completeness_fail += 1
            failed = True
        if not (article.get("date") or article.get("scraped_at")):
            _add(report.issues, "missing_date", "completeness", article, "Date manquante")
            completeness_fail += 1
            failed = True

        # Validité
        content = article.get("content_clean") or article.get("content") or ""
        if len(content.strip()) < 20:
            _add(report.issues, "content_too_short", "validity", article, "Contenu trop court")
            validity_fail += 1
            failed = True
        if not (article.get("source") or "").strip():
            _add(report.issues, "missing_source", "validity", article, "Source manquante")
            validity_fail += 1
            failed = True

        # Cohérence
        url = article.get("url") or ""
        if url and not url.startswith(("http://", "https://")):
            _add(report.issues, "invalid_url", "consistency", article, "URL invalide")
            consistency_fail += 1
            failed = True
        lang = article.get("language_detected") or article.get("language") or ""
        country = article.get("country") or ""
        if country == "Maroc" and lang not in ("ar", "fr", "unknown", ""):
            _add(
                report.issues,
                "lang_country_mismatch",
                "consistency",
                article,
                f"Langue {lang} inhabituelle pour {country}",
            )
            consistency_fail += 1
            failed = True

        if failed:
            report.failed += 1
        else:
            report.passed += 1

    n = max(report.total, 1)
    report.completeness_score = 100 * (1 - completeness_fail / n)
    report.validity_score = 100 * (1 - validity_fail / n)
    report.consistency_score = 100 * (1 - consistency_fail / n)
    return report
