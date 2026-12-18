"""Checks for the whole-article and overlap chunker used by notebook 03."""

from types import SimpleNamespace

from dense_retrieval import text_preprocess


def test_short_article_stays_whole_and_long_article_splits_with_overlap(monkeypatch):
    def encode(text, *, add_special_tokens):
        tokens = len(text) + (2 if add_special_tokens else 0)
        offsets = [(index, index + 1) for index in range(len(text))]
        return SimpleNamespace(ids=range(tokens), offsets=offsets)

    tokenizer = SimpleNamespace(backend_tokenizer=SimpleNamespace(encode=encode))
    monkeypatch.setattr(text_preprocess, "_tokenizer", lambda model_name: tokenizer)
    articles = [
        {"article_id": "law-article-1", "document_id": "law", "text": "ខ្លី"},
        {"article_id": "law-article-2", "document_id": "law", "text": "កា" * 2500},
    ]
    whole, left, right = text_preprocess.build_chunks(articles, "BAAI/bge-m3", str.strip)

    assert whole["text"] == articles[0]["text"]
    assert left["search_char_start"] == 0
    assert right["search_char_end"] == len(articles[1]["text"])
    assert right["search_char_start"] < left["search_char_end"]
    assert right["text"].startswith("កា")
    assert left["text"].endswith("កា")
    assert all(chunk["token_count"] <= text_preprocess.MODEL_TOKEN_LIMIT for chunk in (left, right))
