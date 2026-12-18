"""Runtime configuration for dense retrieval."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RetrievalConfig:
    project_root: Path
    model_name: str = "BAAI/bge-m3"
    collection_name: str = "legal_dense_bge_m3_512"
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
    def article_path(self) -> Path:
        return self.output_dir / "articles.jsonl"

    @property
    def documents_csv(self) -> Path:
        return self.data_dir / "khmer_legals_source.csv"

    @property
    def chroma_path(self) -> Path:
        return self.output_dir / "chroma_db"
