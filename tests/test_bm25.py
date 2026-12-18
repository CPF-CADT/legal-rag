"""Verify Khmer analysis and persisted BM25S retrieval."""

import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.bm25 import Analyzer, BM25Searcher
from legalrag.retrieval.bm25.text_preprocessing import fold_digits, strip_punctuation
from notebook_cells import load_tagged_cells

BUILD_NOTEBOOK = Path(__file__).resolve().parents[1] / "data-pipeline" / "bm25/build_bm25_index.ipynb"
build_index = load_tagged_cells(BUILD_NOTEBOOK, "index-builder")["build_index"]


class AnalyzerTests(unittest.TestCase):
    def test_digits_and_punctuation(self):
        self.assertEqual(fold_digits("ឆ្នាំ២០១៥abc១២ខ្មែរ"), "ឆ្នាំ 2015 abc 12 ខ្មែរ")
        self.assertEqual(strip_punctuation("ច្បាប់។ខ្មែរ៕៖ + $"), "ច្បាប់ ខ្មែរ      ")

    def test_legal_words_are_kept_and_stopwords_removed(self):
        analyzer = Analyzer()
        tokens = analyzer.analyze("មាត្រា១២ ABC២៣ ត្រូវ មិន ហាម អាច ឬ សិទ្ធិ កាតព្វកិច្ច")
        for word in ["12", "abc", "23", "ត្រូវ", "មិន", "ហាម", "អាច", "ឬ", "សិទ្ធិ", "កាតព្វកិច្ច"]:
            self.assertIn(word, tokens)
        self.assertEqual(analyzer.analyze("និង"), [])
        self.assertEqual(analyzer.analyze("។៕៖+$"), [])

    def test_title_is_part_of_the_document(self):
        article = {"title": "Labour Law", "article_number": 12, "text": "ច្បាប់"}
        self.assertIn("labour", Analyzer().analyze_document(article))
        self.assertNotIn("labour", Analyzer(include_context=False).analyze_document(article))

    def test_khmer_word_segmentation(self):
        analyzer = Analyzer()
        self.assertEqual(analyzer.segment("ទោសលួច"), ["ទោស", "លួច"])
        self.assertEqual(analyzer.analyze("ក ខ ABC១២"), ["ក", "ខ", "abc", "12"])


class SavedIndexTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.articles_path = self.root / "data" / "articles.jsonl"
        self.articles_path.parent.mkdir(parents=True)
        config = RetrievalConfig(self.root)
        shutil.copyfile(
            Path(__file__).resolve().parents[1] / "data" / "stopwords_km.txt",
            config.stopwords_path,
        )
        self.rows = [
            {"article_id": "a-1", "document_id": "a", "title": "Labour Law",
             "article_number": 1, "text": "leave leave wage"},
            {"article_id": "a-2", "document_id": "a", "title": "Old Labour Law",
             "article_number": 2, "text": "leave leave leave leave", "legal_status": "superseded"},
            {"article_id": "b-1", "document_id": "b", "title": "Road Law",
             "article_number": 1, "text": "helmet"},
        ]
        self.write_articles()
        self.analyzer = Analyzer(project_root=self.root)
        build_index(self.root, self.analyzer)

    def write_articles(self):
        self.articles_path.write_text(
            "".join(json.dumps(row) + "\n" for row in self.rows), encoding="utf-8"
        )

    def test_load_and_search(self):
        searcher = BM25Searcher(self.root)
        searcher.load()
        results = searcher.search("leave", top_k=1, candidate_count=1)
        self.assertEqual([result["article_id"] for result in results], ["a-1"])
        self.assertEqual(results[0]["article_text"], "leave leave wage")
        self.assertGreater(results[0]["bm25_score"], 0)
        self.assertEqual(searcher.get_article("a", "1")[2], "2")
        self.assertEqual(searcher.filter_options()["titles"], ["Labour Law", "Road Law"])
        self.assertEqual(
            {result["article_id"] for result in searcher.search("leave", include_superseded=True)},
            {"a-1", "a-2"},
        )

    def test_no_matching_terms(self):
        searcher = BM25Searcher(self.root)
        for query in ["", "និង", "absentword"]:
            self.assertEqual(searcher.search(query), [])

    def test_changed_stopwords_require_rebuild(self):
        path = RetrievalConfig(self.root).stopwords_path
        with path.open("a", encoding="utf-8") as stream:
            stream.write("\nhelmet\n")
        with self.assertRaisesRegex(ValueError, "stopwords"):
            BM25Searcher(self.root).load()

    def test_stale_index_and_rebuild(self):
        index_dir = RetrievalConfig(self.root).bm25_path
        report = index_dir / "evaluation_results.json"
        report.write_text("{}", encoding="utf-8")
        unrelated = index_dir / "notes"
        unrelated.mkdir()
        already_loaded = BM25Searcher(self.root)
        already_loaded.load()
        self.rows.reverse()
        self.write_articles()
        with self.assertRaisesRegex(ValueError, "Articles changed"):
            BM25Searcher(self.root).load()
        manifest = build_index(self.root, self.analyzer)
        self.assertEqual(
            {path.name for path in index_dir.iterdir() if path.is_dir()},
            {manifest["build_id"], "notes"},
        )
        self.assertTrue(report.is_file())
        self.assertEqual(already_loaded.search("helmet")[0]["article_id"], "b-1")
        self.assertEqual(BM25Searcher(self.root).search("helmet")[0]["article_id"], "b-1")


if __name__ == "__main__":
    unittest.main()
