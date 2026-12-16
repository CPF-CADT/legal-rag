"""Small checks for whole-article and overlap chunking behavior."""
from dense_retrieval.text_preprocess import _chunk_spans


def test_short_article_stays_whole_and_long_units_overlap():
    count = len
    short = "ខ្លី"
    assert _chunk_spans(short, 20, count) == [(0, len(short))]
    text = "aa\nbb\ncc"
    spans = _chunk_spans(text, 6, count)
    assert len(spans) > 1
    assert spans[1][0] < spans[0][1]
    assert all(count(text[start:end]) <= 5 for start, end in spans)
