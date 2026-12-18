"""Runtime configuration for legal article retrieval."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RetrievalConfig:
    project_root: Path
    model_name: str = "BAAI/bge-m3"
    rerank_enabled: bool = True
    reranker_model: str = "BAAI/bge-reranker-v2-m3"
    reranker_batch_size: int = 8
    reranker_max_length: int = 1024

    @property
    def data_dir(self) -> Path:
        return self.project_root / "data"

    @property
    def output_dir(self) -> Path:
        return self.data_dir / "dense_retrieval"

    @property
    def corpus_path(self) -> Path:
        return self.data_dir / "articles.jsonl"

    @property
    def article_path(self) -> Path:
        return self.corpus_path

    @property
    def stopwords_path(self) -> Path:
        return self.data_dir / "stopwords_km.txt"

    @property
    def documents_csv(self) -> Path:
        return self.data_dir / "khmer_legals_source.csv"

    @property
    def faiss_path(self) -> Path:
        return self.output_dir / "faiss"

    @property
    def faiss_manifest_path(self) -> Path:
        return self.faiss_path / "manifest.json"

    @property
    def bm25_path(self) -> Path:
        return self.data_dir / "bm25"

    @property
    def tfidf_path(self) -> Path:
        return self.output_dir / "tfidf.sqlite3"
