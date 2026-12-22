"""Compatibility layer connecting TF-IDF scripts to the legalrag.retrieval package."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from legalrag.retrieval.bm25 import Analyzer
from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.normalization import normalize_khmer

TOKENIZER_VERSION = "legalrag-bm25-analyzer-khmernltk-v1"


@dataclass(frozen=True)
class PipelineConfig:
    """Paths used by the article-level TF-IDF pipeline."""

    project_root: Path

    @property
    def _retrieval(self) -> RetrievalConfig:
        return RetrievalConfig(project_root=self.project_root)

    @property
    def data_dir(self) -> Path:
        return self._retrieval.data_dir

    @property
    def output_dir(self) -> Path:
        return self._retrieval.output_dir

    @property
    def article_path(self) -> Path:
        return self._retrieval.article_path

    @property
    def documents_csv(self) -> Path:
        return self._retrieval.documents_csv

    @property
    def stopwords_path(self) -> Path:
        return self._retrieval.stopwords_path

    @property
    def tfidf_path(self) -> Path:
        return self._retrieval.tfidf_path

    def create_output_dirs(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def _analyzer() -> Analyzer:
    return Analyzer()


def tokenize(text: str) -> list[str]:
    """Tokenize Khmer legal text using the shared BM25 analyzer."""
    return _analyzer().analyze(text)


__all__ = ["PipelineConfig", "TOKENIZER_VERSION", "normalize_khmer", "tokenize"]
