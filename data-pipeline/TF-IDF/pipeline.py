"""Build the article-level TF-IDF pipeline from prepared articles.jsonl."""

from __future__ import annotations

from contextlib import closing
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PIPELINE = PROJECT_ROOT / "data-pipeline"
for import_path in (PROJECT_ROOT, DATA_PIPELINE):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))

from legalrag.retrieval.config import RetrievalConfig

try:
    from .sqlite_index import build_index
except ImportError:  # Allow direct script execution.
    from sqlite_index import build_index


def build_tfidf_pipeline(config: RetrievalConfig | None = None) -> Path:
    """Build the SQLite TF-IDF index from the final article JSONL corpus."""
    config = config or RetrievalConfig(project_root=PROJECT_ROOT)
    index_path = build_index(config)
    with closing(sqlite3.connect(index_path)) as connection:
        row = connection.execute(
            "SELECT value FROM index_metadata WHERE key = 'document_count'"
        ).fetchone()
    if row is not None:
        print(f"Indexed articles: {row[0]}")
    print(f"Built TF-IDF index: {index_path}")
    return index_path


if __name__ == "__main__":
    build_tfidf_pipeline()
