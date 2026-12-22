"""Build the shared retrieval and grounded-answer runtime."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
import time

from legalrag.answers.service import AnswerService
from legalrag.config import env, env_int
from legalrag.retrieval.bm25 import BM25Searcher
from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.dense import DenseRetriever
from legalrag.retrieval.hybrid import HybridSearcher
from legalrag.retrieval.routing import ArticleAwareRetriever
from legalrag.answers.providers import OllamaTextGenerator

timing_logger = logging.getLogger("uvicorn.error")


@dataclass(frozen=True)
class RuntimeServices:
    retriever: DenseRetriever | BM25Searcher | HybridSearcher | ArticleAwareRetriever
    answer_service: AnswerService


def build_runtime_services(
    project_root: Path,
    *,
    candidate_count: int = 50,
    top_k: int = 3,
    min_similarity: float = 0.35,
) -> RuntimeServices:
    """Create one consistent runtime for both API and Telegram applications."""
    retrieval_backend = env("RETRIEVAL_BACKEND", "hybrid").lower()
    if retrieval_backend == "bm25":
        retriever = BM25Searcher(project_root)
    elif retrieval_backend == "dense":
        retriever = DenseRetriever(project_root, RetrievalConfig(project_root))
    elif retrieval_backend == "hybrid":
        retriever = HybridSearcher(project_root)
    else:
        raise ValueError(f"Unsupported RETRIEVAL_BACKEND: {retrieval_backend}")
    keyword_retriever = retriever if isinstance(retriever, BM25Searcher) else BM25Searcher(project_root)
    retriever = ArticleAwareRetriever(retriever, keyword_retriever)
    load_started = time.perf_counter()
    retriever.load()
    timing_logger.info(
        "retriever_startup_timing backend=%s load_ms=%.1f",
        retrieval_backend, (time.perf_counter() - load_started) * 1000,
    )

    generator = OllamaTextGenerator(
        model=env("OLLAMA_MODEL", "hf.co/aisingapore/Qwen-SEA-LION-v5-9B-GGUF:Q4_K_M"),
        host=env("OLLAMA_HOST", "http://127.0.0.1:11434"),
        timeout_seconds=env_int("OLLAMA_TIMEOUT", 300) or 300,
    )

    return RuntimeServices(
        retriever=retriever,
        answer_service=AnswerService(
            retriever,
            generator,
            candidate_count=candidate_count,
            top_k=top_k,
            min_similarity=min_similarity if retrieval_backend == "dense" else None,
        ),
    )
