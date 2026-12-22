"""Build a saved FAISS HNSW index from already generated dense vectors."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any
from uuid import uuid4

import numpy as np

from ..config import RetrievalConfig
from ..index_lock import index_lock
from .index import (
    INDEX_FILE,
    METADATA_FILE,
    SCHEMA_VERSION,
    index_sha256,
    parse_chunk_metadata,
)

HNSW_M = 32
HNSW_EF_CONSTRUCTION = 200
HNSW_EF_SEARCH = 128
logger = logging.getLogger(__name__)


def published_build_id(manifest_path: Path) -> str | None:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    build_id = manifest.get("build_id") if isinstance(manifest, dict) else None
    if isinstance(build_id, str) and re.fullmatch(r"[0-9a-f]{32}", build_id):
        return build_id
    return None


def build_index(
    config: RetrievalConfig,
    vectors: np.ndarray,
    metadata: bytes,
    search_cleaning: dict[str, Any],
) -> dict[str, Any]:
    """Publish an immutable HNSW index and metadata snapshot through one manifest."""
    import faiss

    chunks = parse_chunk_metadata(metadata)
    if vectors.ndim != 2 or not vectors.size or len(vectors) != len(chunks):
        raise ValueError("Dense vectors and chunk metadata must have matching nonzero row counts.")
    vectors = np.ascontiguousarray(vectors, dtype=np.float32)
    if not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5, rtol=0):
        raise ValueError("Dense index vectors must be finite and L2-normalized.")

    # A single build thread avoids a large OpenMP memory spike in notebook use.
    faiss.omp_set_num_threads(1)
    index = faiss.IndexHNSWFlat(vectors.shape[1], HNSW_M, faiss.METRIC_INNER_PRODUCT)
    index.hnsw.efConstruction = HNSW_EF_CONSTRUCTION
    index.hnsw.efSearch = HNSW_EF_SEARCH
    index.add(vectors)
    build_id = uuid4().hex
    build_dir = config.faiss_path / build_id
    build_dir.mkdir(parents=True)
    pending_manifest = config.faiss_path / f".{build_id}.json"
    try:
        index_path = build_dir / INDEX_FILE
        faiss.write_index(index, str(index_path))
        (build_dir / METADATA_FILE).write_bytes(metadata)
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "build_id": build_id,
            "model": config.model_name,
            "chunk_count": index.ntotal,
            "embedding_dimension": index.d,
            "index_type": "IndexHNSWFlat",
            "hnsw": {
                "m": HNSW_M,
                "ef_construction": HNSW_EF_CONSTRUCTION,
                "ef_search": HNSW_EF_SEARCH,
            },
            "metric": "cosine",
            "search_cleaning": search_cleaning,
            "index_sha256": index_sha256(index_path),
            "metadata_sha256": hashlib.sha256(metadata).hexdigest(),
        }
        pending_manifest.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        with index_lock(config.faiss_path, exclusive=True):
            previous_build_id = published_build_id(config.faiss_manifest_path)
            os.replace(pending_manifest, config.faiss_manifest_path)
    except Exception:
        pending_manifest.unlink(missing_ok=True)
        shutil.rmtree(build_dir)
        raise
    if previous_build_id and previous_build_id != build_id:
        previous_dir = config.faiss_path / previous_build_id
        try:
            shutil.rmtree(previous_dir)
        except FileNotFoundError:
            pass
        except OSError as error:
            logger.warning("Could not remove previous FAISS snapshot %s: %s", previous_dir, error)
    return manifest


def main() -> None:
    """Read cleaning settings on stdin and saved vectors/metadata from disk."""
    config = RetrievalConfig(Path.cwd())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=config.output_dir)
    args = parser.parse_args()
    search_cleaning = json.load(sys.stdin)
    vectors = np.load(args.input_dir / "vectors.npy", mmap_mode="r")
    metadata = (args.input_dir / METADATA_FILE).read_bytes()
    manifest = build_index(config, vectors, metadata, search_cleaning)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
