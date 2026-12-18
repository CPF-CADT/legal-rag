"""Check article-level RRF and metric behavior without loading model weights."""

import unittest
from pathlib import Path

from legalrag.retrieval.hybrid import fuse_rankings
from notebook_cells import load_tagged_cells


EVALUATION_NOTEBOOK = (
    Path(__file__).resolve().parents[1]
    / "data-pipeline/hybrid_retrieval/evaluate_hybrid_retrieval.ipynb"
)


class HybridFusionTests(unittest.TestCase):
    def test_overlap_gets_both_rank_contributions(self):
        bm25 = [{"article_id": "a", "bm25_score": 9.0}, {"article_id": "b", "bm25_score": 2.0}]
        dense = [{"article_id": "b", "best_similarity": 0.8}, {"article_id": "c", "best_similarity": 0.7}]
        results = fuse_rankings(bm25, dense, top_k=3)
        self.assertEqual([item["article_id"] for item in results], ["b", "a", "c"])
        self.assertAlmostEqual(results[0]["hybrid_score"], 1 / 62 + 1 / 61)
        self.assertEqual((results[0]["bm25_rank"], results[0]["dense_rank"]), (2, 1))
        self.assertIsNone(results[1]["dense_rank"])

    def test_empty_and_duplicate_results(self):
        self.assertEqual(fuse_rankings([], []), [])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            fuse_rankings([{"article_id": "a"}, {"article_id": "a"}], [])

    def test_alias_receives_credit_only_once(self):
        metrics = load_tagged_cells(EVALUATION_NOTEBOOK, "evaluation-functions")["_metrics"]
        scores = metrics(["alias", "canonical", "other"], {"canonical": 3}, {"alias": "canonical"})
        self.assertEqual(scores["recall_at_20"], 1.0)
        self.assertEqual(scores["precision_at_3"], 1 / 3)
        self.assertAlmostEqual(scores["ndcg_at_3"], 1.0)


if __name__ == "__main__":
    unittest.main()
