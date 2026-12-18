"""Build a persistent, article-level TF-IDF cosine-similarity index."""

from __future__ import annotations

import hashlib
import json
import math
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PIPELINE = PROJECT_ROOT / "data-pipeline"
for import_path in (PROJECT_ROOT, DATA_PIPELINE):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))

<<<<<<< HEAD
try:
    from .article_ids import assign_article_ids
    from .compat import PipelineConfig, tokenize
    from .constants import IDF_SCHEME, TFIDF_VERSION, TF_SCHEME, TOKENIZER_VERSION
except ImportError:  # Allow `python data-pipeline/TF-IDF/sqlite_index.py`.
    from article_ids import assign_article_ids
    from compat import PipelineConfig, tokenize
    from constants import IDF_SCHEME, TFIDF_VERSION, TF_SCHEME, TOKENIZER_VERSION
=======
from legalrag.retrieval.articles import load_articles
from legalrag.retrieval.bm25 import Analyzer
from legalrag.retrieval.config import RetrievalConfig

try:
    from .constants import IDF_SCHEME, TFIDF_VERSION, TF_SCHEME
except ImportError:  # Allow `python data-pipeline/TF-IDF/sqlite_index.py`.
    from constants import IDF_SCHEME, TFIDF_VERSION, TF_SCHEME
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7


def sha256(path: Path) -> str:
    """Return a stable fingerprint of the corpus used by the index."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


<<<<<<< HEAD
def _article_title_text(article: dict[str, object]) -> str:
    """Return title and structural metadata fields for field-weighted scoring."""
    return " ".join(
        str(article.get(field, ""))
        for field in ("title", "article_number", "chapter_number", "chapter_title")
        if article.get(field)
    )


def _article_body_text(article: dict[str, object]) -> str:
    """Return the article body/description text for field-weighted scoring."""
    return str(article.get("text", "") or "")


def _article_search_text(article: dict[str, object]) -> str:
    """Match the BM25 input fields for an apples-to-apples comparison."""
    return " ".join(
        str(article.get(field, ""))
        for field in ("title", "article_number", "chapter_number", "chapter_title", "text")
        if article.get(field)
    )


def _normalized_tfidf_weights(
    tokens: list[str],
    inverse_document_frequency: dict[str, float],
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


def _read_articles(path: Path) -> list[dict[str, object]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def build_index(config: PipelineConfig | None = None) -> Path:
=======
def build_index(config: RetrievalConfig | None = None) -> Path:
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
    """Create a SQLite index with L2-normalized TF-IDF document vectors."""
    config = config or RetrievalConfig(project_root=Path.cwd())
    if not config.article_path.exists():
        raise FileNotFoundError(f"articles.jsonl is required: {config.article_path}")

    articles = load_articles(config)
    if not articles:
        raise ValueError("articles.jsonl does not contain any article records")

    config.output_dir.mkdir(parents=True, exist_ok=True)
    temporary_path = config.tfidf_path.with_suffix(".sqlite3.tmp")
    if temporary_path.exists():
        temporary_path.unlink()

<<<<<<< HEAD
    article_ids = assign_article_ids(articles)
    title_token_rows = [tokenize(_article_title_text(article)) for article in articles]
    body_token_rows = [tokenize(_article_body_text(article)) for article in articles]
    token_rows = [
        title_tokens + body_tokens
        for title_tokens, body_tokens in zip(title_token_rows, body_token_rows)
    ]
=======
    analyzer = Analyzer(project_root=config.project_root)
    token_rows = [analyzer.analyze_document(article) for article in articles.values()]
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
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
            CREATE INDEX document_terms_by_term ON document_terms(term);
            CREATE TABLE field_document_terms (
                field TEXT NOT NULL,
                row_id INTEGER NOT NULL,
                term TEXT NOT NULL,
                weight REAL NOT NULL,
                PRIMARY KEY (field, row_id, term),
                FOREIGN KEY (row_id) REFERENCES documents(row_id),
                FOREIGN KEY (term) REFERENCES terms(term)
            ) WITHOUT ROWID;
            CREATE INDEX field_document_terms_by_field_term ON field_document_terms(field, term);
            """
        )
        connection.executemany(
            "INSERT INTO documents(row_id, article_id, text) VALUES (?, ?, ?)",
            (
                (row_id, article_id, str(article.get("text", "")))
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
        connection.executemany("INSERT INTO index_metadata(key, value) VALUES (?, ?)", metadata.items())
        connection.commit()
    finally:
        connection.close()

    os.replace(temporary_path, config.tfidf_path)
    return config.tfidf_path


if __name__ == "__main__":
    print(build_index())
