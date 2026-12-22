"""Check the cleaning rules in the text preprocessing notebook."""
import json
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "data-pipeline" / "data-preprocess" / "01_text_preprocessing.ipynb"
ca = ModuleType("clean_articles")
parser = ModuleType("article_parser")
parser.Path = Path
for cell in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]:
    tags = cell["metadata"].get("tags", [])
    if "cleaning-rules" in tags:
        exec(compile("".join(cell["source"]), str(NOTEBOOK), "exec"), vars(ca))
    if "article-parser" in tags:
        exec(compile("".join(cell["source"]), str(NOTEBOOK), "exec"), vars(parser))
CLEAN_PATH = ROOT / "data/articles.clean.jsonl"


def rec(i, number, text="x" * 50, doc="d"):
    return {"article_id": f"{doc}-article-{i}", "document_id": doc, "article_number": number,
            "title": "t", "text": text, "preamble": ""}


class CleaningRules(unittest.TestCase):
    def test_subsection_reference_stays_in_its_source_article(self):
        for marker in ("[START_ARTICLE:216]\n", ""):
            with self.subTest(marker=marker):
                _, articles, _ = parser.parse_document(
                    f"{marker}មាត្រា ២១៦\n"
                    "មាត្រា ២១០ (៥) មានចែង។\n"
                    "(១) ខ្លឹមសារ។\n"
                    "មាត្រា ២១៧\nខ្លឹមសារ។"
                )
                self.assertEqual([article["article_number"] for article in articles], [216, 217])
                self.assertIn("មាត្រា ២១០ (៥)", articles[0]["text"])
                self.assertIn("(១)", articles[0]["text"])

    def test_khmer_digits_and_number_words(self):
        self.assertEqual(ca.to_int("១២៣"), 123)
        self.assertEqual(ca.to_int("ពីរ"), 2)
        self.assertIsNone(ca.to_int("abc"))

    def test_roman_and_toc_lines_are_excluded(self):
        rows = [rec(1, 15, "iii"), rec(2, 68, "ជំពូក ១០ : ទោសបញ្ញត្តិ ៧៦"), rec(3, 1, "ខ្លឹមសារមាត្រា" * 10)]
        body, dropped = ca.classify_front_matter(rows)
        self.assertEqual(len(body), 1)
        self.assertEqual({d["excluded_reason"] for d in dropped}, {"roman_page_marker", "table_of_contents_line"})

    def test_gap_fill_between_exact_anchors(self):
        rows = [rec(i, n) for i, n in enumerate([1, 2, 3, 4, 5, 56, 57, 58, 9, 10, 11, 12], start=1)]
        ca.repair_part(rows)
        self.assertEqual([r["article_number"] for r in rows], list(range(1, 13)))
        self.assertEqual([r["number_status"] for r in rows[5:8]], ["gap_filled"] * 3)

    def test_window_that_cannot_hold_records_stays_unresolved(self):
        labels = list(range(1, 11)) + list(range(14, 18)) + list(range(13, 20))
        rows = [rec(i, n) for i, n in enumerate(labels, start=1)]
        ca.repair_part(rows)
        self.assertTrue(all(r["article_number_raw"] == l for r, l in zip(rows, labels)))

    def test_sparse_document_keeps_increasing_labels(self):
        labels = [7, 11, 18, 19, 21, 23, 24, 25, 26, 27, 34]
        rows = [rec(i, n) for i, n in enumerate(labels, start=1)]
        ca.repair_part(rows)
        self.assertEqual([r["article_number"] for r in rows], labels)

    def test_restart_at_one_starts_new_part(self):
        rows = [rec(i, n) for i, n in enumerate(list(range(1, 8)) + [1, 2, 3], start=1)]
        self.assertEqual([len(p) for p in ca.split_parts(rows)], [7, 3])

    def test_orphan_list_item_is_merged(self):
        rows = [rec(1, 10), rec(2, 12, "(គ) បន្ត" + "x" * 40), rec(3, 11), rec(4, 12)]
        self.assertEqual(ca.merge_orphan_fragments(rows), 1)
        self.assertEqual(len(rows), 3)

    def test_oversized_split_uses_principle_headings(self):
        text = "\n".join(f"គោលការណ៍ {n} ៖ ចំណងជើង\nខ្លឹមសារ {n}" for n in range(1, 6))
        pieces, how = ca.split_oversized(text)
        self.assertEqual(how, "principle_headings")
        self.assertEqual(len(pieces), 5)


@unittest.skipUnless(CLEAN_PATH.exists(), "run the OCR cleanup section in the preprocessing notebook")
class CleanedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with CLEAN_PATH.open(encoding="utf-8") as fh:
            cls.clean = [json.loads(line) for line in fh]

    def test_uids_unique(self):
        self.assertEqual(len({r["article_uid"] for r in self.clean}), len(self.clean))

    def test_no_junk_or_oversized_records(self):
        self.assertTrue(all(not ca.ROMAN_RE.fullmatch(r["text"].strip()) for r in self.clean))
        self.assertLessEqual(max(len(r["text"]) for r in self.clean), 7000)

    def test_number_unique_within_part(self):
        seen = set()
        for r in self.clean:
            if r["article_number"] is not None and r["sub_index"] is None:
                key = (r["document_id"], r["part_index"], r["article_number"])
                self.assertNotIn(key, seen)
                seen.add(key)

    def test_labour_law_numbering_repaired(self):
        labour = {r["article_number"] for r in self.clean
                  if r["document_id"] == "1231" and r["article_number"] is not None}
        for n in (96, 99, 314, 315, 371, 372):
            self.assertIn(n, labour)
        # The current corpus explicitly labels the final provision Article 396.
        self.assertEqual(max(labour), 396)


if __name__ == "__main__":
    unittest.main()
