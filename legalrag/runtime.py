"""Build the shared retrieval and grounded-answer runtime."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from legalrag.answers.service import AnswerService
from legalrag.config import env, env_bool, env_int
from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.dense import DenseRetriever
from legalrag.answers.providers import GeminiTextGenerator, OllamaTextGenerator


@dataclass(frozen=True)
class RuntimeServices:
    retriever: DenseRetriever
    answer_service: AnswerService


def build_runtime_services(
    project_root: Path,
    *,
    candidate_count: int = 50,
    top_k: int = 5,
    min_similarity: float = 0.35,
) -> RuntimeServices:
    """Create one consistent runtime for both API and Telegram applications."""
    retriever = DenseRetriever(
        project_root=project_root,
        config=RetrievalConfig(project_root=project_root),
    )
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
            min_similarity=min_similarity,
        ),
    )
