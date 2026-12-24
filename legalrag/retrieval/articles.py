"""Load legal articles and expose metadata shared by both retrieval backends."""

from __future__ import annotations

import csv
import json
import re
from abc import ABC, abstractmethod
from typing import Any

from .config import RetrievalConfig

_ARTICLE_REF_RE = re.compile(r"(?:មាត្រា|article)\s*(?:ទី\s*)?([0-9០-៩]+)", re.IGNORECASE)
_KHMER_DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")


def article_references(text: object) -> list[str]:
    """Extract explicit article-number mentions, normalized to ASCII digits."""
    if not isinstance(text, str):
        return []
    return list(dict.fromkeys(str(int(value.translate(_KHMER_DIGITS)))
                              for value in _ARTICLE_REF_RE.findall(text)))


def article_number_key(value: object) -> str:
    text = str(value or "").strip().translate(_KHMER_DIGITS)
    return str(int(text)) if text.isdecimal() else text


def build_reverse_reference_index(
    articles: dict[str, dict[str, Any]],
) -> dict[str, dict[str, list[str]]]:
    """Map each book/article number to IDs of articles that cite it."""
    index: dict[str, dict[str, list[str]]] = {}
    for article_id, article in articles.items():
        document_id = str(article.get("document_id", ""))
        for reference in article.get("references", []):
            number = article_number_key(reference)
            if number:
                index.setdefault(document_id, {}).setdefault(number, []).append(article_id)
    return index


def load_articles(config: RetrievalConfig) -> dict[str, dict[str, Any]]:
    articles: dict[str, dict[str, Any]] = {}
    documents: dict[str, dict[str, str]] = {}
    if config.documents_csv.exists():
        with config.documents_csv.open("r", encoding="utf-8-sig", newline="") as stream:
            documents = {
                str(row.get("document_id", "")).strip(): row
                for row in csv.DictReader(stream)
            }
    for line in config.article_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if "article_id" in record:
            flattened = [record]
        else:
            # The preprocessing notebook stores books with articles nested
            # under books, chapters, and sections. Flatten these records to
            # the same shape used by the dense retriever and evaluator.
            flattened = []

            def add_items(book, items, chapter=None, section=None):
                for item in items or []:
                    flattened.append({
                        "article_id": item["article_id"],
                        "document_id": str(book.get("document_id", book.get("book_id", ""))),
                        "article_number": item.get("number", item.get("article_number", "")),
                        "title": book.get("title", ""),
                        "domain": book.get("domain", book.get("category", "")),
                        "source_url": book.get("source_url", ""),
                        "pdf_url": book.get("pdf_url", ""),
                        "publication_date": book.get("publication_date", ""),
                        "legal_status": book.get("legal_status", ""),
                        "chapter_number": chapter.get("number") if chapter else None,
                        "chapter_title": chapter.get("title", "") if chapter else "",
                        "section_number": section.get("number") if section else None,
                        "section_title": section.get("title", "") if section else "",
                        "text": item.get("text", ""),
                        "references": item.get("references"),
                    })

            add_items(record, record.get("articles", []))
            for chapter in record.get("chapters", []):
                add_items(record, chapter.get("articles", []), chapter=chapter)
                for section in chapter.get("sections", []):
                    add_items(record, section.get("articles", []), chapter=chapter, section=section)

        for article in flattened:
            document_id = str(article.get("document_id", "")).strip()
            document = documents.get(document_id, {})
            if document_id.startswith("core-") and not article.get("source_url"):
                article["source_url"] = "https://www.khmerlawcode.com/"
            if not article.get("publication_date"):
                article["publication_date"] = document.get("publication_date") or document.get("publication_year", "")
            catalog_status = (document.get("legal_status") or "").strip()
            article["legal_status"] = (catalog_status or article.get("legal_status") or "").strip().lower()
            refs = article.get("references")
            article["references"] = (
                list(dict.fromkeys(article_number_key(value) for value in refs if article_number_key(value)))
                if isinstance(refs, list) else article_references(article.get("text", ""))
            )
            article_id = str(article["article_id"])
            articles[article_id] = article
    return articles


class ArticleRetriever(ABC):
    _articles: dict[str, dict[str, Any]] | None

    @abstractmethod
    def load(self) -> None:
        """Load the index and article metadata."""

    @staticmethod
    def _in_search_scope(article: dict[str, Any], include_superseded: bool) -> bool:
        return include_superseded or article.get("legal_status") != "superseded"

    def filter_options(self, *, include_superseded: bool = False) -> dict[str, list[str]]:
        """Return filter values for the selected search scope."""
        self.load()
        articles = [
            article for article in (self._articles or {}).values()
            if self._in_search_scope(article, include_superseded)
        ]
        return {
            "titles": sorted({str(article.get("title", "")).strip() for article in articles if article.get("title")}),
            "chapters": sorted({str(article.get("chapter_number", "")).strip() for article in articles if article.get("chapter_number")}),
            "articles": sorted({str(article.get("article_number", "")).strip() for article in articles if article.get("article_number")}),
        }

    def get_article(self, document_id: str, article_number: str) -> tuple[dict[str, Any], str | None, str | None] | None:
        """Read an exact article and its neighbors from the loaded corpus."""
        self.load()
        siblings = [article for article in (self._articles or {}).values()
                    if str(article.get("document_id", "")) == document_id]
        for index, article in enumerate(siblings):
            if str(article.get("article_number", "")).strip() == article_number.strip():
                previous = str(siblings[index - 1].get("article_number", "")) if index else None
                following = str(siblings[index + 1].get("article_number", "")) if index + 1 < len(siblings) else None
                return article, previous, following
        return None

    @staticmethod
    def format_context(results: list[dict[str, Any]]) -> str:
        """Format retrieved articles as context for an answer-generation model."""
        sections = []
        for result in results:
            lines = [f"ប្រភព {result['rank']}: {result['title']}"]
            if result.get("is_reference"):
                source_number = result.get("reference_to_article_number", "")
                if source_number:
                    relation = result.get("reference_relation")
                    label = "យោងមាត្រា" if relation == "cites_main" else "យោងពីមាត្រា"
                    lines.append(f"{label}៖ {source_number}")
            if date := result.get("publication_date"):
                lines.append(f"កាលបរិច្ឆេទ៖ {date}")
            lines.extend([f"មាត្រា: {result['article_number']}", result["answer_context"]])
            sections.append("\n".join(lines))
        return "\n\n---\n\n".join(sections)
