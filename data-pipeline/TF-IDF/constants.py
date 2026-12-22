"""Compatibility constants for the TF-IDF experiment."""

TFIDF_VERSION = "sqlite-tfidf-v2-article-level-fields"
TF_SCHEME = "sublinear: 1 + log(term_frequency)"
IDF_SCHEME = "smoothed: log((1 + N) / (1 + document_frequency)) + 1"
