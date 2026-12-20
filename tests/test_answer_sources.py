"""Answer evidence may use up to five distinct articles."""

import json
import unittest

from legalrag.answers.context import pack_answer_passages
from legalrag.answers.service import (
    build_prompt,
    build_selection_prompt,
    deduplicate_candidates,
    parse_answer_with_sources,
    parse_selected_sources,
)
from legalrag.retrieval.articles import ArticleRetriever


class AnswerSourcesTests(unittest.TestCase):
    def setUp(self):
        self.articles = [
            {"rank": i, "article_id": f"law-{i}", "title": "ច្បាប់សាកល្បង",
             "article_number": i, "answer_context": f"លក្ខខណ្ឌទី {i} ត្រូវអនុវត្ត។ " * 30}
            for i in range(1, 6)
        ]

    def test_selection_accepts_five_but_not_six_sources(self):
        prompt = build_selection_prompt("តើមានលក្ខខណ្ឌអ្វីខ្លះ?", self.articles)
        self.assertIn("5 ប្រភព", prompt)
        selected = parse_selected_sources('{"source_ids":[1,2,3,4,5]}', self.articles)
        self.assertEqual(len(selected), 5)
        self.assertEqual(parse_selected_sources('{"source_ids":[1,2,3,4,5,6]}',
                                                self.articles + [self.articles[0]]), [])

    def test_same_text_in_same_law_is_not_selected_twice(self):
        duplicate = {**self.articles[0], "article_id": "copy", "article_number": 99}
        unique = deduplicate_candidates([self.articles[0], duplicate, self.articles[1]])
        self.assertEqual([row["article_number"] for row in unique], [1, 2])

    def test_five_articles_fit_context_and_validate(self):
        question = "តើមានលក្ខខណ្ឌអ្វីខ្លះ?"
        rows, context = pack_answer_passages(
            question, self.articles, ArticleRetriever.format_context, build_prompt, 7168,
        )
        self.assertEqual(len(rows), 5)
        self.assertLessEqual(len(build_prompt(question, context).encode("utf-8")), 7168)
        claims = [
            {"text": f"លក្ខខណ្ឌទី {i} ត្រូវអនុវត្ត។", "source_id": i}
            for i in range(1, 6)
        ]
        answer, sources = parse_answer_with_sources(
            json.dumps({"claims": claims}, ensure_ascii=False), rows, question,
        )
        self.assertEqual(len(sources), 5)
        self.assertIn("មាត្រា 1 និង 2 និង 3 និង 4 និង 5", answer)

    def test_answer_claim_accepts_text_and_source_id_without_quote(self):
        raw = json.dumps({
            "claims": [{"text": "ត្រូវជូនដំណឹងយ៉ាងហោចណាស់ 5 ថ្ងៃ។", "source_id": 2}]
        }, ensure_ascii=False)

        answer, sources = parse_answer_with_sources(raw, self.articles)

        self.assertIn("យ៉ាងហោចណាស់ 5 ថ្ងៃ", answer)
        self.assertEqual(sources, [self.articles[1]])


if __name__ == "__main__":
    unittest.main()
