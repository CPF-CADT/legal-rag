"""Compatibility constants for the TF-IDF experiment."""

from bm25.constants import TOKENIZER_VERSION

TFIDF_VERSION = "sqlite-tfidf-v1-article-level"
TF_SCHEME = "sublinear: 1 + log(term_frequency)"
IDF_SCHEME = "smoothed: log((1 + N) / (1 + document_frequency)) + 1"
