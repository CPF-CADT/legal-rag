"""Compatibility constants for the TF-IDF experiment."""

try:
    from .compat import TOKENIZER_VERSION
except ImportError:
    from compat import TOKENIZER_VERSION

TFIDF_VERSION = "sqlite-tfidf-v2-article-level-fields"
TF_SCHEME = "sublinear: 1 + log(term_frequency)"
IDF_SCHEME = "smoothed: log((1 + N) / (1 + document_frequency)) + 1"
