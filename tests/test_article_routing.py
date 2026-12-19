"""Article-number searches use BM25 while general questions keep their backend."""

import unittest
from pathlib import Path

from legalrag.retrieval.routing import ArticleAwareRetriever, referenced_article_number
from legalrag.web.config import Settings
from legalrag.web.schemas import SearchFilters
from legalrag.web.services import SearchService


class FakeRetriever:
    def __init__(self, results=None):
        self.results = results or []
        self.queries = []

    def load(self):
        pass

    def search(self, query, *, candidate_count, top_k, include_superseded=False):
        self.queries.append(query)
        return self.results[:top_k]

    def filter_options(self, *, include_superseded=False):
        return {}

    def get_article(self, document_id, article_number):
        return None


class ArticleRoutingTests(unittest.TestCase):
    def test_recognizes_explicit_article_number_only(self):
        self.assertEqual(referenced_article_number("មាត្រា ៣៥៧"), "357")
        self.assertEqual(referenced_article_number("Article 357"), "357")
        self.assertIsNone(referenced_article_number("ឆ្នាំ ២០២០"))
        self.assertIsNone(referenced_article_number("មាត្រា ៣៥៧ និង មាត្រា ៣៥៨"))

    def test_specific_article_uses_bm25_and_checks_exact_number(self):
        general = FakeRetriever([{"article_id": "dense"}])
        keyword = FakeRetriever([
            {"article_id": "mention", "article_number": 360, "bm25_score": 5.0},
            {"article_id": "wanted", "article_number": 357, "bm25_score": 4.0},
        ])
        retriever = ArticleAwareRetriever(general, keyword)
        rows = retriever.search("មាត្រា ៣៥៧", top_k=5)
        self.assertEqual([row["article_id"] for row in rows], ["wanted"])
        self.assertEqual(rows[0]["rank"], 1)
        self.assertEqual(general.queries, [])
        self.assertEqual(keyword.queries, ["មាត្រា ៣៥៧"])
        self.assertEqual(retriever.search("ទោសលួច")[0]["article_id"], "dense")

    def test_web_article_filter_adds_number_before_retrieval(self):
        retriever = FakeRetriever([{"article_id": "wanted", "article_number": "357"}])
        service = SearchService(retriever, Settings(project_root=Path.cwd()))
        response = service.search("ក្រមព្រហ្មទណ្ឌ", 5, SearchFilters(article_number="357"))
        self.assertEqual(response.count, 1)
        self.assertEqual(retriever.queries, ["ក្រមព្រហ្មទណ្ឌ មាត្រា 357"])


if __name__ == "__main__":
    unittest.main()
