"""Article record IDs must follow legal article numbers, not list positions."""

import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "article_ids", ROOT / "data-pipeline/dense_retrieval/article_ids.py"
)
article_ids = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(article_ids)


class ArticleRecordIdTests(unittest.TestCase):
    def test_id_uses_declared_number_instead_of_position(self):
        ids = article_ids.article_record_ids("1231", [165, 166, 167])
        self.assertEqual(ids[1], "1231-article-166")

    def test_duplicate_numbers_remain_unique(self):
        ids = article_ids.article_record_ids("1231", [166, 166, None])
        self.assertEqual(ids, [
            "1231-article-166-record-1",
            "1231-article-166-record-2",
            "1231-record-3",
        ])
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
