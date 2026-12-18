"""Compatibility constants for the TF-IDF experiment."""

<<<<<<< HEAD
try:
    from .compat import TOKENIZER_VERSION
except ImportError:
    from compat import TOKENIZER_VERSION

TFIDF_VERSION = "sqlite-tfidf-v2-article-level-fields"
=======
TFIDF_VERSION = "sqlite-tfidf-v1-article-level"
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
TF_SCHEME = "sublinear: 1 + log(term_frequency)"
IDF_SCHEME = "smoothed: log((1 + N) / (1 + document_frequency)) + 1"
