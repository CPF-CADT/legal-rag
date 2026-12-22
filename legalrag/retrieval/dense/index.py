"""Load and search the saved FAISS index and its ordered chunk metadata."""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

from ..config import RetrievalConfig
from ..index_lock import index_lock
from .text_preprocessing import clean_search_text, normalize_text

INDEX_FILE = "index.faiss"
METADATA_FILE = "chunk_metadata.jsonl"
SCHEMA_VERSION = 1


def index_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def parse_chunk_metadata(data: bytes) -> list[dict[str, str]]:
    chunks = [json.loads(line) for line in data.splitlines() if line.strip()]
    chunk_ids = {chunk["chunk_id"] for chunk in chunks}
    if len(chunk_ids) != len(chunks) or any(not chunk["article_id"] for chunk in chunks):
        raise ValueError("The dense index requires unique chunk IDs and an article ID per chunk.")
    return chunks


class LocalDenseIndex:
    """Resolve FAISS row positions back to chunk records and legal articles."""

    def __init__(self, config: RetrievalConfig) -> None:
        if not config.faiss_manifest_path.is_file():
            raise FileNotFoundError(
                f"Dense index not found: {config.faiss_manifest_path}. "
                "Run data-pipeline/dense_retrieval/dense_text_embedding.ipynb first."
            )
        with index_lock(config.faiss_path):
            self._load_snapshot(config)

    def _load_snapshot(self, config: RetrievalConfig) -> None:
        import faiss

        manifest = json.loads(config.faiss_manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("Unsupported FAISS index version. Rebuild the dense index.")
        if manifest["model"] != config.model_name:
            raise ValueError("Dense index and configured embedding model differ. Rebuild the index.")
        if manifest.get("index_type") != "IndexHNSWFlat":
            raise ValueError("Dense index must be HNSW. Rebuild it with the dense embedding notebook.")
        hnsw_settings = manifest.get("hnsw") or {}
        if not all(isinstance(hnsw_settings.get(key), int) and hnsw_settings[key] > 0
                   for key in ("m", "ef_construction", "ef_search")):
            raise ValueError("Dense HNSW settings are missing. Rebuild the index.")

        build_dir = config.faiss_path / manifest["build_id"]
        index_path = build_dir / INDEX_FILE
        metadata = (build_dir / METADATA_FILE).read_bytes()
        if (
            hashlib.sha256(metadata).hexdigest() != manifest["metadata_sha256"]
            or index_sha256(index_path) != manifest["index_sha256"]
        ):
            raise ValueError("Dense index or metadata differs from its manifest. Rebuild the index.")
        self._chunks = parse_chunk_metadata(metadata)
        self._index = faiss.read_index(str(index_path))
        if (
            not isinstance(self._index, faiss.IndexHNSWFlat)
            or self._index.metric_type != faiss.METRIC_INNER_PRODUCT
            or self._index.ntotal != len(self._chunks)
            or self._index.ntotal != manifest["chunk_count"]
            or self._index.d != manifest["embedding_dimension"]
            or self._index.hnsw.nb_neighbors(1) != hnsw_settings["m"]
            or self._index.hnsw.efConstruction != hnsw_settings["ef_construction"]
        ):
            raise ValueError("Dense index layout differs from its manifest. Rebuild the index.")
        self._index.hnsw.efSearch = hnsw_settings["ef_search"]
        self._cleaning = manifest["search_cleaning"]

    @property
    def article_ids(self) -> set[str]:
        return {chunk["article_id"] for chunk in self._chunks}

    def encode_query(self, model: Any, query: str) -> np.ndarray:
        text = clean_search_text(normalize_text(query), self._cleaning)
        if not text:
            raise ValueError("Query is empty after search cleaning")
        vectors = model.encode(
            [text], normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False
        )
        return np.ascontiguousarray(vectors, dtype=np.float32)

    def rank_articles(
        self,
        query_vector: np.ndarray,
        *,
        article_count: int,
        candidate_count: int = 50,
        eligible: Callable[[str], bool] | None = None,
    ) -> list[tuple[str, dict[str, Any]]]:
        """Group matching chunks by article, in order of best chunk similarity."""
        if sys.platform == "darwin":
            import faiss

            # The macOS Torch and FAISS wheels bundle separate OpenMP runtimes.
            # Avoid parallel FAISS searches on each calling thread.
            faiss.omp_set_num_threads(1)
        total_chunks = self._index.ntotal
        fetch_count = min(total_chunks, max(candidate_count, article_count))
        while True:
            scores, positions = self._index.search(query_vector, fetch_count)
            by_article: dict[str, dict[str, Any]] = {}
            for position, score in zip(positions[0], scores[0]):
                if position < 0:
                    continue
                chunk = self._chunks[int(position)]
                article_id = chunk["article_id"]
                if eligible is not None and not eligible(article_id):
                    continue
                similarity = float(score)
                by_article.setdefault(article_id, {"matches": []})["matches"].append(
                    {
                        "chunk_id": chunk["chunk_id"],
                        "text": chunk["text"],
                        "distance": 1.0 - similarity,
                        "similarity": similarity,
                    }
                )
            if len(by_article) >= article_count or fetch_count == total_chunks:
                return list(by_article.items())
            fetch_count = min(total_chunks, fetch_count * 2)
