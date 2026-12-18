"""Dense BGE-M3 retrieval backed by a local FAISS index."""

from .index import LocalDenseIndex
from .searcher import DenseRetriever

__all__ = ["DenseRetriever", "LocalDenseIndex"]
