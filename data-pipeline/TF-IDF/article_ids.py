"""Assign stable, unique canonical article IDs for TF-IDF indexing and evaluation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence


def assign_article_ids(articles: Sequence[Mapping[str, object]]) -> list[str]:
    """Return a unique string ID for every article record in corpus order."""
    seen: dict[str, int] = {}
    assigned: list[str] = []
    for index, article in enumerate(articles, start=1):
        raw_id = str(article.get("article_id") or "").strip()
        if not raw_id:
            document_id = str(article.get("document_id") or "doc").strip().replace(" ", "-")
            article_number = str(article.get("article_number") or index).strip().replace(" ", "-")
            raw_id = f"{document_id}-{article_number}"
        count = seen.get(raw_id, 0)
        seen[raw_id] = count + 1
        assigned.append(raw_id if count == 0 else f"{raw_id}-{count}")
    return assigned


__all__ = ["assign_article_ids"]
