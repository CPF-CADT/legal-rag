"""Grounded answer service shared by the API and Telegram bot."""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
import os
import re
import time
import unicodedata
from pathlib import Path
from typing import Any, Protocol

timing_logger = logging.getLogger("uvicorn.error")

class Retriever(Protocol):
    def search(self, query: str, *, candidate_count: int, top_k: int) -> list[dict[str, Any]]: ...
    def format_context(self, results: list[dict[str, Any]]) -> str: ...


INSUFFICIENT_EVIDENCE_MESSAGE = (
    "🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។\n\n"
    "សូមសរសេរសំណួរឡើងវិញជាភាសាខ្មែរ ឬបន្ថែមព័ត៌មានលម្អិត ដូចជា៖\n"
    "- ឈ្មោះច្បាប់\n"
    "- លេខមាត្រា\n"
    "- ប្រធានបទច្បាប់"
)

INSUFFICIENT_ANSWER_MARKERS = (
    "មិនអាចរកឃើញព័ត៌មានគ្រប់គ្រាន់",
    "មិនមានព័ត៌មានគ្រប់គ្រាន់",
)
DEFAULT_TEMPLATE_PATH = Path(__file__).resolve().parent / "prompts" / "khmer_legal_answer.txt"


@dataclass
class AnswerResult:
    answer: str
    sources: list[dict[str, Any]]
    has_sufficient_evidence: bool
    usage: dict[str, int]
    retrieved_context: str = ""


class AnswerGenerationError(RuntimeError):
    """LLM failure that preserves retrieved context for diagnostics."""

    def __init__(self, cause: Exception, context: str, sources: list[dict[str, Any]]) -> None:
        super().__init__(str(cause))
        self.context = context
        self.sources = sources


def load_prompt_template(path: Path | None = None) -> str:
    template_path = Path(
        os.environ.get(
            "ANSWER_PROMPT_TEMPLATE_PATH",
            os.environ.get(
                "PROMPT_TEMPLATE_PATH",
                os.environ.get("TEMPLATE", str(path or DEFAULT_TEMPLATE_PATH)),
            ),
        )
    )
    if not template_path.is_file():
        raise FileNotFoundError(f"Prompt template not found: {template_path}")
    return template_path.read_text(encoding="utf-8")


def build_prompt(question: str, context: str, template: str | None = None) -> str:
    return (template or load_prompt_template()).format(question=question, context=context)


def remove_inline_references(answer: str) -> str:
    """Remove model-added source citations; sources are rendered separately."""
    return re.sub(r"\s*\([^()\n]*ប្រភព[^()\n]*\)", "", answer).strip()


_KHMER_DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")
_NUMBERS = re.compile(r"[0-9]+(?:[.,][0-9]+)?")
DISCLAIMER = "នេះជាព័ត៌មានទូទៅ មិនមែនជាដំបូន្មានផ្នែកច្បាប់ទេ។"


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", text))


def _numbers(text: str) -> set[str]:
    return {match.replace(",", ".") for match in _NUMBERS.findall(text.translate(_KHMER_DIGITS))}


def parse_answer_with_sources(raw: str, results: list[dict[str, Any]],
                              question: str = "") -> tuple[str, list[dict[str, Any]]] | None:
    """Validate each generated claim against an exact excerpt from its source."""
    start = raw.find("{")
    if start < 0:
        return None
    try:
        payload, _ = json.JSONDecoder().raw_decode(raw[start:])
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None
    claims = payload.get("claims")
    if not isinstance(claims, list) or not 1 <= len(claims) <= 3:
        return None
    texts: list[str] = []
    source_ids: list[int] = []
    for claim in claims:
        if not isinstance(claim, dict):
            return None
        statement, source_id, quote = claim.get("text"), claim.get("source_id"), claim.get("quote")
        if (not isinstance(statement, str) or not statement.strip()
                or type(source_id) is not int or not 1 <= source_id <= len(results)
                or not isinstance(quote, str) or not 8 <= len(quote.strip()) <= 600):
            return None
        source = results[source_id - 1]
        article_text = str(source.get("answer_context") or source.get("article_text") or "")
        if _compact(quote) not in _compact(article_text):
            return None
        if not _numbers(statement).issubset(_numbers(quote)):
            return None
        # A licence's expiry age is not evidence of the minimum age to drive.
        if ("អាយុ" in question and "បើកបរ" in question
                and "សុពលភាព" not in question and "បន្ត" not in question
                and "សុពលភាព" in quote and "យ៉ាងតិច" not in quote):
            return None
        texts.append(remove_inline_references(statement.strip()))
        if source_id not in source_ids:
            source_ids.append(source_id)
    if len(source_ids) > 2 or any(not text for text in texts):
        return None
    answer = "\n".join(texts)
    return f"{answer}\n\n{DISCLAIMER}", [results[number - 1] for number in source_ids]


class AnswerService:
    def __init__(
        self,
        retriever: Retriever,
        generator: Any,
        *,
        candidate_count: int = 100,
        top_k: int = 5,
        min_similarity: float | None = 0.35,
        prompt_template_path: Path | None = None,
    ) -> None:
        self.retriever = retriever
        self.generator = generator
        self.candidate_count = candidate_count
        self.top_k = top_k
        self.min_similarity = min_similarity
        self.prompt_template = load_prompt_template(prompt_template_path)

    def answer(self, question: str, *, top_k: int | None = None) -> AnswerResult:
        started = time.perf_counter()
        retrieval_top_k = self.top_k if top_k is None else top_k
        results = self.retriever.search(
            question,
            candidate_count=self.candidate_count,
            top_k=retrieval_top_k,
        )
        retrieved_at = time.perf_counter()
        if not results or (
            self.min_similarity is not None
            and results[0].get("best_similarity") is not None
            and results[0]["best_similarity"] < self.min_similarity
        ):
            timing_logger.info(
                "answer_timing retrieval_ms=%.1f generation_ms=0.0 total_ms=%.1f outcome=insufficient",
                (retrieved_at - started) * 1000,
                (time.perf_counter() - started) * 1000,
            )
            return AnswerResult(INSUFFICIENT_EVIDENCE_MESSAGE, [], False, {})

        context = self.retriever.format_context(results)
        try:
            generated = self.generator.generate(build_prompt(question, context, self.prompt_template))
        except Exception as exc:
            raise AnswerGenerationError(exc, context, results) from exc
        timing_logger.info(
            "answer_timing retrieval_ms=%.1f generation_ms=%.1f total_ms=%.1f",
            (retrieved_at - started) * 1000,
            (time.perf_counter() - retrieved_at) * 1000,
            (time.perf_counter() - started) * 1000,
        )
        parsed = parse_answer_with_sources(generated, results, question)
        if parsed is None:
            return AnswerResult(INSUFFICIENT_EVIDENCE_MESSAGE, [], False, {}, context)
        answer, sources = parsed
        if any(marker in answer for marker in INSUFFICIENT_ANSWER_MARKERS):
            return AnswerResult(answer, [], False, {}, context)
        if not sources:
            return AnswerResult(INSUFFICIENT_EVIDENCE_MESSAGE, [], False, {}, context)
        return AnswerResult(
            answer,
            sources,
            True,
            dict(getattr(self.generator, "last_usage", {}) or {}),
            context,
        )
