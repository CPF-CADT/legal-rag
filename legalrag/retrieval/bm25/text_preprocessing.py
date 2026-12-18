"""Normalize and tokenize BM25 queries and articles with the same rules."""

from __future__ import annotations

import hashlib
import unicodedata
from collections.abc import Mapping, Sequence
from importlib.metadata import version
from pathlib import Path
from typing import Any

import regex

from legalrag.config import PROJECT_ROOT

from .. import normalization, tokenization
from ..config import RetrievalConfig
from ..normalization import KHMER_DIGITS, normalize_khmer
from ..tokenization import khmer_word_tokens, read_stopwords

TOKENIZER = "khmernltk"
CONTEXT_FIELDS = ("title", "article_number", "chapter_title", "section_title")
DIGIT_BOUNDARY_PATTERN = r"(?<=[\p{L}\p{M}])(?=[0-9])|(?<=[0-9])(?=[\p{L}\p{M}])"

def fold_digits(text: str) -> str:
    """Convert Khmer digits to ASCII and separate digit runs from letters and marks."""
    return regex.sub(DIGIT_BOUNDARY_PATTERN, " ", text.translate(KHMER_DIGITS))


def strip_punctuation(text: str) -> str:
    """Replace Unicode punctuation and symbols with spaces."""
    return "".join(" " if unicodedata.category(char)[0] in {"P", "S"} else char for char in text)


def context_text(article: Mapping[str, Any]) -> str:
    """Join the law title, article number, chapter and section, skipping empty values."""
    number = article.get("article_number")
    values = [
        article.get("title"),
        f"មាត្រា {number}" if number is not None else None,
        article.get("chapter_title"),
        article.get("section_title"),
    ]
    return " | ".join(str(value).strip() for value in values if value and str(value).strip())


class Analyzer:
    """Apply identical ordered text processing to articles and search queries."""

    def __init__(
        self, include_context: bool = True, *, project_root: Path = PROJECT_ROOT
    ) -> None:
        self.include_context = include_context
        self.stopwords = read_stopwords(RetrievalConfig(project_root).stopwords_path)

    def document_text(self, article: Mapping[str, Any]) -> str:
        """Put the article's context in front of its text before analysis."""
        text = article["text"]
        if not isinstance(text, str):
            raise TypeError("Article text must be a string")
        prefix = context_text(article) if self.include_context else ""
        return f"{prefix}\n{text}" if prefix else text

    def prepare(self, text: str) -> str:
        """Normalize, fold digits, lowercase, then remove punctuation."""
        return strip_punctuation(fold_digits(normalize_khmer(text)).lower())

    def segment(self, text: str) -> list[str]:
        return khmer_word_tokens(text)

    def remove_stopwords(self, tokens: Sequence[str]) -> list[str]:
        return [token for token in tokens if token not in self.stopwords]

    def analyze(self, text: str) -> list[str]:
        """Return the final tokens for a query or a document."""
        prepared_text = self.prepare(text)
        tokens = self.segment(prepared_text)
        return self.remove_stopwords(tokens)

    def analyze_document(self, article: Mapping[str, Any]) -> list[str]:
        return self.analyze(self.document_text(article))

    def config(self) -> dict[str, Any]:
        """Describe every setting that changes tokens, including code and package versions."""
        packages = ["regex", "khmer-nltk", "sklearn-crfsuite", "python-crfsuite", "scikit-learn"]
        code = b"\n".join(
            Path(path).read_bytes()
            for path in (__file__, normalization.__file__, tokenization.__file__)
        )
        return {
            "tokenizer": TOKENIZER,
            "include_context": self.include_context,
            "context_fields": list(CONTEXT_FIELDS),
            "stopwords": sorted(self.stopwords),
            "unicode_database_version": unicodedata.unidata_version,
            "package_versions": {package: version(package) for package in packages},
            "code_sha256": hashlib.sha256(code).hexdigest(),
        }

    def assert_compatible(self, saved: Mapping[str, Any]) -> None:
        """Refuse an index that was built with different settings."""
        current = self.config()
        differences = sorted(key for key in saved.keys() | current.keys()
                             if saved.get(key) != current.get(key))
        if differences:
            raise ValueError(f"Analyzer settings differ from the index ({', '.join(differences)}). "
                             "Rebuild the BM25 index.")

    @classmethod
    def from_config(cls, saved: Mapping[str, Any], *, project_root: Path) -> "Analyzer":
        """Recreate the analyzer using the shared stopwords and check index compatibility."""
        analyzer = cls(include_context=saved["include_context"], project_root=project_root)
        analyzer.assert_compatible(saved)
        return analyzer
