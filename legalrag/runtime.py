"""Build the shared retrieval and grounded-answer runtime."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from legalrag.answers.service import AnswerService
from legalrag.config import env, env_int
from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.dense import DenseRetriever
from legalrag.retrieval.bm25.retriever import BM25Retriever
from legalrag.retrieval.hybrid import HybridRetriever
from legalrag.answers.providers import GeminiTextGenerator, OllamaTextGenerator


@dataclass(frozen=True)
class RuntimeServices:
    retriever: Any
    answer_service: AnswerService


def build_runtime_services(
    project_root: Path,
    *,
    candidate_count: int = 50,
    top_k: int = 5,
    min_similarity: float = 0.35,
) -> RuntimeServices:
    """Create the configured retrieval backend and grounded-answer service."""
    retrieval_config = RetrievalConfig(project_root=project_root)
    retrieval_backend = env("RETRIEVAL_BACKEND", "dense").lower()
    if retrieval_backend == "dense":
        retriever = DenseRetriever(project_root=project_root, config=retrieval_config)
    elif retrieval_backend == "bm25":
        retriever = BM25Retriever(project_root=project_root, config=retrieval_config)
    elif retrieval_backend == "hybrid":
        retriever = HybridRetriever(
            DenseRetriever(project_root=project_root, config=retrieval_config),
            BM25Retriever(project_root=project_root, config=retrieval_config),
            rrf_k=env_int("RETRIEVAL_RRF_K", 60) or 60,
        )
    else:
        raise ValueError("RETRIEVAL_BACKEND must be one of: bm25, dense, hybrid")
    retriever.load()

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
            min_similarity=min_similarity if retrieval_backend == "dense" else 0.0,
        ),
    )
