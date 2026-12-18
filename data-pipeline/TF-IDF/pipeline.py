"""Build the article-level TF-IDF pipeline from prepared articles.jsonl."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PIPELINE = PROJECT_ROOT / "data-pipeline"
for import_path in (PROJECT_ROOT, DATA_PIPELINE):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))

try:
    from .compat import PipelineConfig
    from .sqlite_index import build_index
except ImportError:  # Allow direct script execution.
    from compat import PipelineConfig
    from sqlite_index import build_index


def build_tfidf_pipeline(config: PipelineConfig | None = None) -> Path:
    """Build the SQLite TF-IDF index from the final article JSONL corpus."""
    config = config or PipelineConfig(project_root=Path.cwd())
    config.create_output_dirs()
    index_path = build_index(config)
    article_count = sum(1 for line in config.article_path.open(encoding="utf-8") if line.strip())
    print(f"Indexed articles: {article_count}")
    print(f"Built TF-IDF index: {index_path}")
    return index_path


if __name__ == "__main__":
    build_tfidf_pipeline()
