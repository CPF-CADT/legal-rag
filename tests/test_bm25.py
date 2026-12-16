"""BM25 scoring, analyzer and saved-index checks. Run: python -m unittest discover -s tests"""

from __future__ import annotations

import json
import math
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from legalrag.retrieval.bm25 import (
    Analyzer,
    BM25,
    BM25Retriever,
    BM25Searcher,
    InvertedIndex,
    build_index,
)
from legalrag.retrieval.bm25.analyzer import (
    _normalized_code_sha256,
    fold_digits,
    strip_punctuation,
)


def naive_bm25(documents, query_tokens, k1=1.5, b=0.75):
    """Independent reference: scan every document without using the index."""
    total = len(documents)
    average = sum(map(len, documents.values())) / total if total else 0.0
    result = {}
    for document_id, tokens in documents.items():
        score = 0.0
        for term, query_frequency in Counter(query_tokens).items():
            frequency = tokens.count(term)
            if frequency and average:
                df = sum(term in other for other in documents.values())
                idf = math.log(1 + (total - df + 0.5) / (df + 0.5))
                denominator = frequency + k1 * (1 - b + b * len(tokens) / average)
                score += query_frequency * idf * frequency * (k1 + 1) / denominator
        result[document_id] = score
    return result


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.documents = {"d1": ["ច្បាប់", "ច្បាប់", "កម្មករ"],
                          "d2": ["ច្បាប់", "ពាណិជ្ជកម្ម"], "d3": ["កម្មករ"]}
        self.index = InvertedIndex.from_tokens(self.documents)
        self.scorer = BM25(self.index)

    def test_idf(self):
        self.assertAlmostEqual(self.scorer.idf("ច្បាប់"), math.log(1.6), places=14)

    def test_hand_calculated_score(self):
        query = ["ច្បាប់", "កម្មករ"]
        self.assertAlmostEqual(self.scorer.scores(query)["d1"], 0.9621424372628560, places=13)
        rows = self.scorer.contributions(query, "d1")
        self.assertAlmostEqual(sum(row["partial_score"] for row in rows), 0.9621424372628560, places=13)

    def test_matches_naive_reference(self):
        queries = [[], ["absent"], ["ច្បាប់"], ["ច្បាប់", "កម្មករ"], ["ច្បាប់", "ច្បាប់", "absent"]]
        for k1, b in [(1.5, 0.75), (0.0, 0.0), (2.2, 1.0)]:
            scorer = BM25(self.index, k1=k1, b=b)
            for query in queries:
                fast = scorer.scores(query)
                for document_id, expected in naive_bm25(self.documents, query, k1, b).items():
                    self.assertAlmostEqual(fast.get(document_id, 0.0), expected, places=12)

    def test_empty_index_and_documents(self):
        for documents in [{}, {"empty": []}, {"empty": [], "a": ["x"]}]:
            fast = BM25(InvertedIndex.from_tokens(documents)).scores(["x"])
            for document_id, expected in naive_bm25(documents, ["x"]).items():
                self.assertAlmostEqual(fast.get(document_id, 0.0), expected)

    def test_invalid_input(self):
        for k1, b in [(-1, 0.75), (math.inf, 0.75), (math.nan, 0.75), (1.5, -0.1), (1.5, 1.1)]:
            with self.assertRaises(ValueError):
                BM25(self.index, k1=k1, b=b)
        for tokens in [[""], ["two words"], [1]]:
            with self.assertRaises(ValueError):
                InvertedIndex.from_tokens({"bad": tokens})


class AnalyzerTests(unittest.TestCase):
    def test_code_hash_ignores_crlf_vs_lf(self):
        lf = b"def tokenize():\n    return []\n"
        crlf = lf.replace(b"\n", b"\r\n")
        self.assertEqual(_normalized_code_sha256(lf), _normalized_code_sha256(crlf))

    def test_digits_and_punctuation(self):
        self.assertEqual(fold_digits("ឆ្នាំ២០១៥abc១២ខ្មែរ"), "ឆ្នាំ 2015 abc 12 ខ្មែរ")
        self.assertEqual(strip_punctuation("ច្បាប់។ខ្មែរ៕៖ + $"), "ច្បាប់ ខ្មែរ      ")

    def test_spelling_map_is_shared_by_documents_and_queries(self):
        analyzer = Analyzer(tokenizer="syllable_ngrams")
        self.assertEqual(analyzer.prepare("សំរាក"), analyzer.prepare("សម្រាក"))
        self.assertEqual(analyzer.analyze("សំរាក"), analyzer.analyze("សម្រាក"))

    def test_stopwords_are_unchanged_by_prepare(self):
        analyzer = Analyzer(tokenizer="syllable_ngrams")
        changed = sorted(word for word in analyzer.stopwords if analyzer.prepare(word) != word)
        self.assertEqual(changed, [], f"stopwords changed by prepare(): {changed}")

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

    def test_syllable_ngrams(self):
        analyzer = Analyzer(tokenizer="syllable_ngrams")
        self.assertEqual(analyzer.analyze("ក ខ ABC១២"), ["ក", "ខ", "abc", "12"])
        self.assertEqual(analyzer.analyze("កខ"), ["ក", "ខ", "កខ"])


class SavedIndexTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        self.articles_path = folder / "articles.jsonl"
        self.index_dir = folder / "bm25"
        self.rows = [
            {"article_id": "a-1", "title": "Labour Law", "article_number": 1, "text": "leave leave wage"},
            {"article_id": "a-2", "title": "Road Law", "article_number": 2, "text": "helmet"},
            {"article_id": "a-3", "title": "Rest Law", "article_number": 3, "text": "សំរាក"},
        ]
        self.write(self.rows)
        self.analyzer = Analyzer(tokenizer="syllable_ngrams")
        build_index(self.articles_path, self.index_dir, self.analyzer)

    def write(self, rows):
        self.articles_path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")

    def searcher(self, **options):
        return BM25Searcher(self.index_dir, self.articles_path, **options)

    def test_search_returns_article_with_title(self):
        result = self.searcher().search("leave")[0]
        self.assertEqual((result["article_id"], result["title"]), ("a-1", "Labour Law"))
        self.assertEqual(result["article_text"], "leave leave wage")
        self.assertEqual(result["matched_terms"], ["leave"])

    def test_title_terms_are_indexed_and_searchable(self):
        searcher = self.searcher()
        self.assertIn("labour", searcher.index.postings)
        results = searcher.search("Labour")
        self.assertEqual([result["article_id"] for result in results], ["a-1"])
        self.assertEqual(results[0]["matched_terms"], ["labour"])

    def test_law_article_query_routes_to_exact_article(self):
        results = self.searcher().search("Labour Law + article 1")
        self.assertEqual([result["article_id"] for result in results], ["a-1"])
        self.assertTrue(results[0]["exact_match"])

    def test_spelling_variant_matches_indexed_article(self):
        searcher = self.searcher()
        self.assertEqual(searcher.search("សម្រាក")[0]["article_id"], "a-3")
        self.assertEqual(searcher.search("សំរាក")[0]["article_id"], "a-3")

    def test_queries_with_nothing_to_match(self):
        searcher = self.searcher()
        for query in ["", "និង", "absentword"]:
            self.assertEqual(searcher.search(query), [])
        with self.assertRaises(ValueError):
            searcher.search("leave", top_k=-1)
        with self.assertRaises(ValueError):
            searcher.explain("leave", "missing")

    def test_filter_matching_nothing_returns_no_results(self):
        retriever = BM25Retriever(
            self.articles_path.parent,
            articles_path=self.articles_path,
            index_dir=self.index_dir,
        )
        self.assertEqual(
            retriever.search("leave", filters={"title": "No such law"}),
            [],
        )

    def test_parameters_change_without_rebuilding(self):
        first = self.searcher().search("leave")[0]["score"]
        second = self.searcher(k1=2.0, b=0.3).search("leave")[0]["score"]
        self.assertNotEqual(first, second)

    def test_changed_articles_are_rejected(self):
        self.write(self.rows[:1])
        with self.assertRaisesRegex(ValueError, "Articles changed"):
            self.searcher()

    def test_altered_index_is_rejected(self):
        path = self.index_dir / "index.json"
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "does not match its manifest"):
            self.searcher()

    def test_different_analyzer_settings_are_rejected(self):
        path = self.index_dir / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["analyzer_config"]["stopwords"] = []
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Analyzer settings differ"):
            self.searcher()

    def test_duplicate_article_id_is_rejected(self):
        self.write(self.rows + self.rows[:1])
        with self.assertRaisesRegex(ValueError, "Duplicate article_id"):
            build_index(self.articles_path, self.index_dir, self.analyzer)


if __name__ == "__main__":
    unittest.main()
