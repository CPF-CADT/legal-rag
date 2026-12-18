"""Build the local ChromaDB HNSW index with cosine distance."""

from __future__ import annotations

import json
from typing import Any

import numpy as np

from .config import PipelineConfig


def build_index(
    chunks: list[dict[str, Any]], vectors: np.ndarray, config: PipelineConfig,
    *, cleaning_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    import chromadb

    if vectors.ndim != 2:
        raise ValueError("Embeddings must be a two-dimensional matrix")
    if len(chunks) != len(vectors):
        raise ValueError("Chunk and embedding counts do not match")
    if not chunks or vectors.shape[1] == 0:
        raise ValueError("Cannot index an empty embedding matrix")
    if len({chunk["chunk_id"] for chunk in chunks}) != len(chunks):
        raise ValueError("Duplicate chunk IDs")

    collection_metadata = {"model": config.model_name}
    if cleaning_config is not None:
        collection_metadata["search_cleaning"] = json.dumps(cleaning_config, ensure_ascii=False)
    config.create_output_dirs()
    client = chromadb.PersistentClient(path=str(config.chroma_path))
    if config.collection_name in {item.name for item in client.list_collections()}:
        client.delete_collection(config.collection_name)

    collection = client.create_collection(
        name=config.collection_name,
        metadata=collection_metadata,
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=None,
    )
    hnsw = collection.configuration.get("hnsw") or {}
    if hnsw.get("space") != "cosine":
        raise RuntimeError("Chroma did not configure an HNSW cosine index")
    for start in range(0, len(chunks), config.chroma_batch_size):
        batch = chunks[start : start + config.chroma_batch_size]
        collection.add(
            ids=[chunk["chunk_id"] for chunk in batch],
            embeddings=vectors[start : start + config.chroma_batch_size].tolist(),
            documents=[chunk["text"] for chunk in batch],
            metadatas=[{"article_id": chunk["article_id"]} for chunk in batch],
        )
    stored_vectors = collection.count()
    if stored_vectors != len(chunks):
        raise RuntimeError("Chroma vector count differs from the chunk count")
    return {
        "collection": config.collection_name,
        "path": str(config.chroma_path),
        "stored_vectors": stored_vectors,
        "dimension": int(vectors.shape[1]),
        "algorithm": "hnsw",
        "metric": "cosine",
    }
