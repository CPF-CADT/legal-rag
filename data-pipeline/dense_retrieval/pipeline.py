"""End-to-end orchestration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .chroma_index import build_index
from .text_preprocess import build_chunks, prepare_articles
from .config import PipelineConfig
from .embeddings import embed_chunks


def run_pipeline(config: PipelineConfig, *, reuse_articles: bool = False) -> dict[str, Any]:
    config.create_output_dirs()
    if reuse_articles:
        if not config.article_path.is_file():
            raise FileNotFoundError(f"Prepared articles missing: {config.article_path}")
        with config.article_path.open(encoding="utf-8") as stream:
            articles = [json.loads(line) for line in stream if line.strip()]
    else:
        articles = prepare_articles(config)
    chunks = build_chunks(articles, config)
    vectors = embed_chunks(chunks, config)
    index = build_index(chunks, vectors, config)
    return {
        "articles": len(articles),
        "chunks": len(chunks),
        "embedding_shape": list(vectors.shape),
        "index": index,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rebuild the active BGE-M3 dense index")
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--from-source", action="store_true", help="reparse OCR articles instead of using articles.jsonl")
    args = parser.parse_args()
    result = run_pipeline(PipelineConfig(args.project_root.resolve()), reuse_articles=not args.from_source)
    print(json.dumps(result, ensure_ascii=False, indent=2))
