"""BGE-M3 embedding generation and persistence."""

from __future__ import annotations

from typing import Any

import numpy as np
import torch

from .config import PipelineConfig
from .text_preprocess import clean_text, write_jsonl
from sentence_transformers import SentenceTransformer


def embed_chunks(chunks: list[dict[str, Any]], config: PipelineConfig) -> np.ndarray:
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = SentenceTransformer(config.model_name, device=device)
    print(f"Embedding device: {device}; batch size: {config.embedding_batch_size}")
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
    return vectors
