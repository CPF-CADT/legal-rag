"""Regression checks for FAISS score semantics and the published row mapping."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.dense import LocalDenseIndex
from notebook_cells import load_tagged_cells

BUILD_NOTEBOOK = Path(__file__).resolve().parents[1] / "data-pipeline" / "dense_retrieval/dense_text_embedding.ipynb"
build_index = load_tagged_cells(BUILD_NOTEBOOK, "index-builder")["build_index"]


class DenseIndexTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.config = RetrievalConfig(Path(directory.name))
        self.metadata = self.config.project_root / "chunks.jsonl"
        self.chunks = [
            {"chunk_id": "a-1", "article_id": "a", "text": "best chunk"},
            {"chunk_id": "a-2", "article_id": "a", "text": "another chunk"},
            {"chunk_id": "b-1", "article_id": "b", "text": "other article"},
        ]
        self.metadata.write_text(
            "".join(json.dumps(chunk) + "\n" for chunk in self.chunks), encoding="utf-8"
        )
        self.vectors = np.array([[1, 0], [0.8, 0.6], [0.6, 0.8]], dtype=np.float32)
        build_index(self.config, self.vectors, self.metadata.read_bytes(), {})

    def test_grouped_ranking_preserves_cosine_scores_and_row_ids(self):
        index = LocalDenseIndex(self.config)
        manifest = json.loads(self.config.faiss_manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["index_type"], "IndexHNSWFlat")
        self.assertEqual(manifest["hnsw"], {"m": 32, "ef_construction": 200, "ef_search": 128})
        self.assertEqual(index._index.hnsw.efSearch, 128)
        query = np.array([[1, 0]], dtype=np.float32)
        ranked = index.rank_articles(query, article_count=2, candidate_count=1)
        self.assertEqual([article_id for article_id, _ in ranked], ["a", "b"])
        self.assertEqual(
            [match["chunk_id"] for match in ranked[0][1]["matches"]], ["a-1", "a-2"]
        )
        other = ranked[1][1]["matches"][0]
        self.assertEqual(other["text"], "other article")
        self.assertAlmostEqual(other["similarity"], 0.6)
        self.assertAlmostEqual(other["distance"], 0.4)

        filtered = index.rank_articles(
            query, article_count=1, candidate_count=1, eligible=lambda article_id: article_id == "b"
        )
        self.assertEqual([article_id for article_id, _ in filtered], ["b"])

    def test_rejects_reordered_published_metadata(self):
        manifest = json.loads(self.config.faiss_manifest_path.read_text(encoding="utf-8"))
        snapshot = self.config.faiss_path / manifest["build_id"] / "chunk_metadata.jsonl"
        snapshot.write_text(
            "".join(json.dumps(chunk) + "\n" for chunk in reversed(self.chunks)), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "differs from its manifest"):
            LocalDenseIndex(self.config)

    def test_failed_rebuild_preserves_published_index(self):
        with self.assertRaisesRegex(ValueError, "L2-normalized"):
            build_index(self.config, self.vectors * 2, self.metadata.read_bytes(), {})
        self.assertEqual(LocalDenseIndex(self.config).article_ids, {"a", "b"})

    def test_successful_rebuild_retires_previous_snapshot(self):
        previous = json.loads(self.config.faiss_manifest_path.read_text(encoding="utf-8"))
        previous_dir = self.config.faiss_path / previous["build_id"]
        loaded_index = LocalDenseIndex(self.config)
        history = self.config.faiss_path / ("a" * 32)
        history.mkdir()

        snapshot = build_index(self.config, self.vectors[:2], b"".join(
            json.dumps(chunk).encode() + b"\n" for chunk in self.chunks[:2]
        ), {})

        self.assertFalse(previous_dir.exists())
        self.assertTrue((self.config.faiss_path / snapshot["build_id"]).is_dir())
        self.assertTrue(history.is_dir())
        self.assertEqual(LocalDenseIndex(self.config).article_ids, {"a"})
        self.assertEqual(loaded_index.article_ids, {"a", "b"})

    def test_rejects_non_hnsw_manifest(self):
        manifest = json.loads(self.config.faiss_manifest_path.read_text(encoding="utf-8"))
        manifest["index_type"] = "IndexFlatIP"
        self.config.faiss_manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "must be HNSW"):
            LocalDenseIndex(self.config)


if __name__ == "__main__":
    unittest.main()
