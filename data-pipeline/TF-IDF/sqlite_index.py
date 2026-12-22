"""Build a persistent, article-level TF-IDF cosine-similarity index."""

from __future__ import annotations

import hashlib
import json
import math
import os
import sqlite3
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PIPELINE = PROJECT_ROOT / "data-pipeline"
for import_path in (PROJECT_ROOT, DATA_PIPELINE):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))

from legalrag.retrieval.articles import load_articles
from legalrag.retrieval.bm25 import Analyzer
from legalrag.retrieval.bm25.text_preprocessing import context_text
from legalrag.retrieval.config import RetrievalConfig

try:
    from .constants import IDF_SCHEME, TFIDF_VERSION, TF_SCHEME
except ImportError:  # Allow `python data-pipeline/TF-IDF/sqlite_index.py`.
    from constants import IDF_SCHEME, TFIDF_VERSION, TF_SCHEME


def sha256(path: Path) -> str:
    """Return a stable fingerprint of the corpus used by the index."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _article_title_text(article: Mapping[str, Any]) -> str:
    """Return the law title and structural metadata matching BM25 context fields."""
    return context_text(article)


def _article_body_text(article: Mapping[str, Any]) -> str:
    """Return the article body text for field-weighted scoring."""
    text = article.get("text", "")
    if text is None:
        return ""
    if not isinstance(text, str):
        raise TypeError("Article text must be a string")
    return text


def _normalized_tfidf_weights(
    tokens: Sequence[str],
    inverse_document_frequency: Mapping[str, float],
) -> dict[str, float]:
    """Compute an L2-normalized sublinear TF-IDF vector for a token sequence."""
    counts = Counter(tokens)
    unnormalized = {
        term: (1.0 + math.log(count)) * inverse_document_frequency[term]
        for term, count in counts.items()
        if term in inverse_document_frequency
    }
    norm = math.sqrt(sum(weight * weight for weight in unnormalized.values()))
    if not norm:
        return {}
    return {term: weight / norm for term, weight in unnormalized.items()}


def build_index(config: RetrievalConfig | None = None) -> Path:
    """Create a SQLite index with L2-normalized TF-IDF document and field vectors."""
    config = config or RetrievalConfig(project_root=PROJECT_ROOT)
    if not config.article_path.exists():
        raise FileNotFoundError(f"articles.jsonl is required: {config.article_path}")

    articles = load_articles(config)
    if not articles:
        raise ValueError("articles.jsonl does not contain any article records")

    config.output_dir.mkdir(parents=True, exist_ok=True)
    temporary_path = config.tfidf_path.with_suffix(".sqlite3.tmp")
    if temporary_path.exists():
        temporary_path.unlink()

    analyzer = Analyzer(project_root=config.project_root)
    title_token_rows = [
        analyzer.analyze(_article_title_text(article)) if analyzer.include_context else []
        for article in articles.values()
    ]
    body_token_rows = [
        analyzer.analyze(_article_body_text(article))
        for article in articles.values()
    ]
    token_rows = [
        title_tokens + body_tokens
        for title_tokens, body_tokens in zip(title_token_rows, body_token_rows)
    ]

    document_frequency: Counter[str] = Counter()
    for tokens in token_rows:
        document_frequency.update(set(tokens))
    document_count = len(articles)
    inverse_document_frequency = {
        term: math.log((1 + document_count) / (1 + frequency)) + 1.0
        for term, frequency in document_frequency.items()
    }

    connection = sqlite3.connect(temporary_path)
    try:
        connection.executescript(
            """
            CREATE TABLE index_metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE documents (
                row_id INTEGER PRIMARY KEY,
                article_id TEXT NOT NULL UNIQUE,
                text TEXT NOT NULL
            );
            CREATE TABLE terms (
                term TEXT PRIMARY KEY,
                document_frequency INTEGER NOT NULL,
                idf REAL NOT NULL
            ) WITHOUT ROWID;
            CREATE TABLE document_terms (
                row_id INTEGER NOT NULL,
                term TEXT NOT NULL,
                weight REAL NOT NULL,
                PRIMARY KEY (row_id, term),
                FOREIGN KEY (row_id) REFERENCES documents(row_id),
                FOREIGN KEY (term) REFERENCES terms(term)
            ) WITHOUT ROWID;
            CREATE TABLE field_document_terms (
                field TEXT NOT NULL,
                row_id INTEGER NOT NULL,
                term TEXT NOT NULL,
                weight REAL NOT NULL,
                PRIMARY KEY (field, row_id, term),
                FOREIGN KEY (row_id) REFERENCES documents(row_id),
                FOREIGN KEY (term) REFERENCES terms(term)
            ) WITHOUT ROWID;
            """
        )
        connection.executemany(
            "INSERT INTO documents(row_id, article_id, text) VALUES (?, ?, ?)",
            (
                (row_id, article_id, _article_body_text(article))
                for row_id, (article_id, article) in enumerate(articles.items(), start=1)
            ),
        )
        connection.executemany(
            "INSERT INTO terms(term, document_frequency, idf) VALUES (?, ?, ?)",
            (
                (term, frequency, inverse_document_frequency[term])
                for term, frequency in document_frequency.items()
            ),
        )

        for row_id, (tokens, title_tokens, body_tokens) in enumerate(
            zip(token_rows, title_token_rows, body_token_rows), start=1
        ):
            normalized = _normalized_tfidf_weights(tokens, inverse_document_frequency)
            if normalized:
                connection.executemany(
                    "INSERT INTO document_terms(row_id, term, weight) VALUES (?, ?, ?)",
                    ((row_id, term, weight) for term, weight in normalized.items()),
                )

            for field_name, field_tokens in (("title", title_tokens), ("text", body_tokens)):
                field_weights = _normalized_tfidf_weights(field_tokens, inverse_document_frequency)
                if field_weights:
                    connection.executemany(
                        "INSERT INTO field_document_terms(field, row_id, term, weight) VALUES (?, ?, ?, ?)",
                        ((field_name, row_id, term, weight) for term, weight in field_weights.items()),
                    )

        connection.executescript(
            """
            CREATE INDEX document_terms_by_term ON document_terms(term);
            CREATE INDEX field_document_terms_by_field_term ON field_document_terms(field, term);
            """
        )

        metadata = {
            "tfidf_version": TFIDF_VERSION,
            "analyzer_config": json.dumps(analyzer.config(), sort_keys=True),
            "articles_sha256": sha256(config.article_path),
            "document_count": str(document_count),
            "term_count": str(len(document_frequency)),
            "index_unit": "article",
            "tf_scheme": TF_SCHEME,
            "idf_scheme": IDF_SCHEME,
            "document_vectors_normalized": "true",
            "field_vectors": "title,text",
        }
        connection.executemany(
            "INSERT INTO index_metadata(key, value) VALUES (?, ?)", metadata.items()
        )
        connection.commit()
    except Exception:
        connection.close()
        temporary_path.unlink(missing_ok=True)
        raise
    else:
        connection.close()

    os.replace(temporary_path, config.tfidf_path)
    return config.tfidf_path


if __name__ == "__main__":
    print(build_index())
