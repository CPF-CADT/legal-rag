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

from legalrag.retrieval.articles import load_articles
from legalrag.retrieval.bm25 import Analyzer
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


def build_index(config: RetrievalConfig | None = None) -> Path:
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

    analyzer = Analyzer(project_root=config.project_root)
    token_rows = [analyzer.analyze_document(article) for article in articles.values()]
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

        for row_id, tokens in enumerate(token_rows, start=1):
            counts = Counter(tokens)
            unnormalized = {
                term: (1.0 + math.log(count)) * inverse_document_frequency[term]
                for term, count in counts.items()
            }
            norm = math.sqrt(sum(weight * weight for weight in unnormalized.values()))
            if norm:
                connection.executemany(
                    "INSERT INTO document_terms(row_id, term, weight) VALUES (?, ?, ?)",
                    ((row_id, term, weight / norm) for term, weight in unnormalized.items()),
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
        }
        connection.executemany("INSERT INTO index_metadata(key, value) VALUES (?, ?)", metadata.items())
        connection.commit()
    finally:
        connection.close()

    os.replace(temporary_path, config.tfidf_path)
    return config.tfidf_path


if __name__ == "__main__":
    print(build_index())
