"""Phase 2 checks. Run: python -m unittest discover -s tests
Unit tests use tiny synthetic records; integration tests read data/articles.clean.jsonl
(run `python data-pipeline/clean_articles/clean_articles.py` first, otherwise they are skipped)."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("clean_articles", ROOT / "data-pipeline/clean_articles/clean_articles.py")
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)
CLEAN_PATH = ROOT / "data/articles.clean.jsonl"


def rec(i, number, text="x" * 50, doc="d"):
    return {"article_id": f"{doc}-article-{i}", "document_id": doc, "article_number": number,
            "title": "t", "text": text, "preamble": ""}


class CleaningRules(unittest.TestCase):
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

    def test_duplicate_number_report_groups_source_records_without_rewriting(self):
        rows = [rec(1, 166, doc="1231"), rec(2, 166, doc="1231"), rec(3, 167, doc="1231")]
        groups = ca.duplicate_number_groups(rows)
        self.assertEqual(list(groups), [("1231", "166")])
        self.assertEqual([row["article_number"] for row in rows], [166, 166, 167])


@unittest.skipUnless(CLEAN_PATH.exists(), "run the cleaning script first")
class CleanedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # cls.clean = [json.loads(line) for line in CLEAN_PATH.open(encoding="utf-8")]
        with CLEAN_PATH.open(encoding="utf-8") as fh:
            cls.clean = [json.loads(line) for line in fh]

    def test_uids_unique(self):
        self.assertEqual(len({r["article_uid"] for r in self.clean}), len(self.clean))

    def test_no_junk_or_oversized_records(self):
        self.assertTrue(all(not ca.ROMAN_RE.fullmatch(r["text"].strip()) for r in self.clean))
        self.assertLessEqual(max(len(r["text"]) for r in self.clean), 7000)

    def test_repeated_source_numbers_are_kept(self):
        repeated = [r for r in self.clean if r["document_id"] == "1231" and r["article_number"] == 58]
        self.assertGreaterEqual(len(repeated), 2)
        self.assertTrue(all(r["number_status"] == "repeated_number" for r in repeated))

    def test_two_oversized_single_article_records_are_split(self):
        for document_id in ("6988", "8950"):
            parts = [r for r in self.clean if r["document_id"] == document_id
                     and str(r.get("parent_article_id", "")).endswith("-article-3")]
            self.assertGreater(len(parts), 1, document_id)

    def test_duplicate_report_lists_119_pairs(self):
        report = (ROOT / "docs/duplicates.md").read_text(encoding="utf-8")
        self.assertIn("Found **119** repeated document/article-number pairs", report)

    def test_labour_law_numbering_repaired(self):
        labour = {r["article_number"] for r in self.clean
                  if r["document_id"] == "1231" and r["article_number"] is not None}
        for n in (96, 314, 336, 372):
            self.assertIn(n, labour)
        self.assertEqual(max(labour), 395)


if __name__ == "__main__":
    unittest.main()
