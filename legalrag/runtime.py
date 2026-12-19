"""Build the shared retrieval and grounded-answer runtime."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
import time

from legalrag.answers.service import AnswerService
from legalrag.config import env, env_bool, env_int
from legalrag.retrieval.bm25 import BM25Searcher
from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.dense import DenseRetriever
from legalrag.retrieval.hybrid import HybridSearcher
from legalrag.retrieval.routing import ArticleAwareRetriever
from legalrag.answers.providers import GeminiTextGenerator, OllamaTextGenerator

timing_logger = logging.getLogger("uvicorn.error")


@dataclass(frozen=True)
class RuntimeServices:
    retriever: DenseRetriever | BM25Searcher | HybridSearcher | ArticleAwareRetriever
    answer_service: AnswerService


def build_runtime_services(
    project_root: Path,
    *,
    candidate_count: int = 50,
    top_k: int = 5,
    min_similarity: float = 0.35,
) -> RuntimeServices:
    """Create one consistent runtime for both API and Telegram applications."""
    retrieval_backend = env("RETRIEVAL_BACKEND", "dense").lower()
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

    backend = env("LLM_BACKEND", "ollama").lower()
    if backend == "ollama":
        generator = OllamaTextGenerator(
            model=env("OLLAMA_MODEL", "gemma3:12b"),
            host=env("OLLAMA_HOST", "http://127.0.0.1:11434"),
            timeout_seconds=env_int("OLLAMA_TIMEOUT", 300) or 300,
        )
    elif backend == "gemini":
        generator = GeminiTextGenerator(
            model=env("GEMINI_MODEL", "gemini-3.8-flash"),
            max_output_tokens=env_int("GEMINI_MAX_OUTPUT_TOKENS"),
            thinking_budget=env_int("GEMINI_THINKING_BUDGET", 0) or 0,
            thinking_level=env("GEMINI_THINKING_LEVEL", "low"),
            retry_attempts=env_int("GEMINI_RETRY_ATTEMPTS", 3) or 3,
            retry_backoff_seconds=float(env("GEMINI_RETRY_BACKOFF_SECONDS", "1")),
            api_keys_file=env(
                "GEMINI_API_KEYS_FILE",
                "legalrag/web/secrets/gemini_api_keys.txt",
            ),
        )
    else:
        raise ValueError(f"Unsupported LLM_BACKEND: {backend}")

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
