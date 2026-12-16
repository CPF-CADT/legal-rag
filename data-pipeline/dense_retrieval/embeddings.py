"""BGE-M3 embedding generation and persistence."""

from __future__ import annotations

import json
from typing import Any

import numpy as np

from .config import PipelineConfig
from .text_preprocess import clean_text, write_jsonl
from sentence_transformers import SentenceTransformer


def embed_chunks(chunks: list[dict[str, Any]], config: PipelineConfig) -> np.ndarray:

    model = SentenceTransformer(config.model_name)
    vectors = model.encode(
        [clean_text(chunk["search_text"]) for chunk in chunks],
        batch_size=config.embedding_batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype("float32")
    np.save(config.embedding_path, vectors)
    write_jsonl(
        config.metadata_path,
        [{"chunk_id": chunk["chunk_id"], "article_id": chunk["article_id"], "text": chunk["text"]} for chunk in chunks],
    )
    config.manifest_path.write_text(
        json.dumps(
            {
                "model": config.model_name,
                "chunk_count": len(chunks),
                "embedding_dimension": int(vectors.shape[1]),
                "normalized_embeddings": True,
                "chunk_size_chars": config.chunk_size_chars,
                "chunk_overlap_chars": config.chunk_overlap_chars,
                "collection_name": config.collection_name,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return vectors
