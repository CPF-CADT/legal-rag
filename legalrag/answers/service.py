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

from .context import best_excerpt, pack_answer_passages, prompt_budget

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
MAX_ANSWER_SOURCES = 5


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


def build_selection_prompt(question: str, candidates: list[dict[str, Any]],
                           snippet_bytes: int = 400) -> str:
    lines = []
    for number, article in enumerate(candidates, 1):
        snippet = best_excerpt(question, article, snippet_bytes)
        date = article.get("publication_date")
        version = f" | កាលបរិច្ឆេទ៖ {date}" if date else ""
        lines.append(
            f"{number}. {article.get('title', '')}{version} | មាត្រា {article.get('article_number', '')}\n{snippet}"
        )
    return (
        "ជ្រើសតែលេខប្រភពដែលមានខ្លឹមសារឆ្លើយសំណួរខាងក្រោមដោយផ្ទាល់។ "
        "ជ្រើសប្រភពតិចបំផុត ច្រើនបំផុត 5 ប្រភព។ ប្រភពនីមួយៗត្រូវបន្ថែមព័ត៌មានចាំបាច់ខុសពីប្រភពដែលបានជ្រើសរួច។ "
        "កុំជ្រើសប្រភពដែលគ្រាន់តែបញ្ជាក់ឡើងវិញនូវខ្លឹមសារដូចគ្នា។ "
        "បើសំណួរបញ្ជាក់ឈ្មោះច្បាប់ ឬឆ្នាំ សូមផ្តល់អាទិភាពដល់ច្បាប់ ឬកំណែដែលត្រូវគ្នា។ "
        "រកមើលចម្លើយជាក់លាក់ ដូចជា ចំនួនថ្ងៃ ចំនួនប្រាក់ ឬទណ្ឌកម្ម មុនជ្រើស។ "
        "ប្រភពដែលគ្រាន់តែមានប្រធានបទស្រដៀងគ្នាមិនគ្រប់គ្រាន់។ "
        "បើគ្មានប្រភពឆ្លើយចំ សូមជ្រើសបញ្ជីទទេ។ "
        "ឆ្លើយតែ JSON ទម្រង់ {\"source_ids\":[1,2,3,4,5]}។ បញ្ជីអាចមានលេខតិចជាងនេះ។\n\n"
        f"សំណួរ៖ {question}\n\nប្រភព៖\n" + "\n\n".join(lines)
    )


def parse_selected_sources(raw: str, candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    start = raw.find("{")
    if start < 0:
        return []
    try:
        payload, _ = json.JSONDecoder().raw_decode(raw[start:])
    except json.JSONDecodeError:
        return []
    ids = payload.get("source_ids") if isinstance(payload, dict) else None
    if not isinstance(ids, list) or len(ids) > MAX_ANSWER_SOURCES or any(type(i) is not int or i < 1 or i > len(candidates) for i in ids):
        return []
    return [{**candidates[i - 1], "rank": rank} for rank, i in enumerate(dict.fromkeys(ids), 1)]


def deduplicate_candidates(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove repeated article text from the same law, keeping retrieval order."""
    seen: set[tuple[str, str, str]] = set()
    unique = []
    for article in candidates:
        title = str(article.get("title") or "")
        content = _compact(str(article.get("answer_context") or article.get("article_text") or ""))
        date = str(article.get("publication_date") or "")
        key = (title, date, content or str(article.get("article_id") or article.get("article_number") or ""))
        if key in seen:
            continue
        seen.add(key)
        unique.append({**article, "rank": len(unique) + 1})
    return unique


def remove_inline_references(answer: str) -> str:
    """Remove model-added source citations; sources are rendered separately."""
    return re.sub(r"\s*\([^()\n]*ប្រភព[^()\n]*\)", "", answer).strip()


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", text))


def parse_answer_with_sources(
    raw: str,
    results: list[dict[str, Any]],
    question: str = "",
) -> tuple[str, list[dict[str, Any]]] | None:
    """Validate each generated claim against an exact excerpt from its source."""
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None
    claims = payload.get("claims")
    if not isinstance(claims, list) or not 1 <= len(claims) <= MAX_ANSWER_SOURCES:
        return None
    texts: list[str] = []
    source_ids: list[int] = []
    for claim in claims:
        if not isinstance(claim, dict):
            return None
        statement, source_id = claim.get("text"), claim.get("source_id")
        if (not isinstance(statement, str) or not statement.strip()
                or type(source_id) is not int or not 1 <= source_id <= len(results)):
            return None
        texts.append(remove_inline_references(statement))
        if source_id not in source_ids:
            source_ids.append(source_id)
    if len(source_ids) > MAX_ANSWER_SOURCES or any(not text for text in texts):
        return None
    answer = " ".join(texts)
    sources = [
        {key: value for key, value in results[number - 1].items() if key != "_answer_passages"}
        for number in source_ids
    ]
    by_law: dict[str, list[str]] = {}
    for source in sources:
        by_law.setdefault(str(source.get("title", "")), []).append(str(source.get("article_number", "")))
    references = "។ ".join(
        f"មាត្រា {' និង '.join(numbers)} នៃ{title}" for title, numbers in by_law.items()
    )
    return f"{answer}\n\nយោង៖ {references}។", sources


class AnswerService:
    def __init__(
        self,
        retriever: Retriever,
        generator: Any,
        *,
        candidate_count: int = 100,
        top_k: int = 3,
        min_similarity: float | None = 0.35,
        prompt_template_path: Path | None = None,
    ) -> None:
        self.retriever = retriever
        self.generator = generator
        self.candidate_count = candidate_count
        self.top_k = top_k
        self.min_similarity = min_similarity
        self.prompt_template = load_prompt_template(prompt_template_path)

    def _select_articles(self, question: str, candidates: list[dict[str, Any]],
                         budget: int) -> list[dict[str, Any]]:
        selected: list[dict[str, Any]] = []
        batches = [candidates[i:i + 10] for i in range(0, len(candidates), 10)]
        while batches:
            batch = batches.pop(0)
            snippet_bytes = 400
            prompt = build_selection_prompt(question, batch, snippet_bytes)
            while len(prompt.encode("utf-8")) > budget and snippet_bytes > 100:
                snippet_bytes = max(100, snippet_bytes - 50)
                prompt = build_selection_prompt(question, batch, snippet_bytes)
            if len(prompt.encode("utf-8")) > budget:
                if len(batch) == 1:
                    continue
                middle = len(batch) // 2
                batches[:0] = [batch[:middle], batch[middle:]]
                continue
            raw = self.generator.generate(prompt)
            selected.extend(parse_selected_sources(raw, batch))
        selected = deduplicate_candidates(selected)
        if len(selected) > MAX_ANSWER_SOURCES:
            snippet_bytes = 400
            prompt = build_selection_prompt(question, selected, snippet_bytes)
            while len(prompt.encode("utf-8")) > budget and snippet_bytes > 100:
                snippet_bytes = max(100, snippet_bytes - 50)
                prompt = build_selection_prompt(question, selected, snippet_bytes)
            if len(prompt.encode("utf-8")) > budget:
                return []
            selected = parse_selected_sources(self.generator.generate(prompt), selected)
        return [{**row, "rank": rank} for rank, row in enumerate(selected, 1)]

    def answer(self, question: str, *, top_k: int | None = None) -> AnswerResult:
        started = time.perf_counter()
        retrieval_top_k = self.top_k if top_k is None else top_k
        candidates = self.retriever.search(
            question,
            candidate_count=self.candidate_count,
            top_k=max(retrieval_top_k, 20),
        )
        candidates = deduplicate_candidates(candidates)
        retrieved_at = time.perf_counter()
        if not candidates or (
            self.min_similarity is not None
            and candidates[0].get("best_similarity") is not None
            and candidates[0]["best_similarity"] < self.min_similarity
        ):
            timing_logger.info(
                "answer_timing retrieval_ms=%.1f generation_ms=0.0 total_ms=%.1f outcome=insufficient",
                (retrieved_at - started) * 1000,
                (time.perf_counter() - started) * 1000,
            )
            return AnswerResult(INSUFFICIENT_EVIDENCE_MESSAGE, [], False, {})

        budget = prompt_budget(self.generator)
        try:
            results = self._select_articles(question, candidates, budget)
        except Exception as exc:
            raise AnswerGenerationError(exc, "", candidates) from exc
        if not results:
            return AnswerResult(INSUFFICIENT_EVIDENCE_MESSAGE, [], False, {})
        results, context = pack_answer_passages(
            question, results, self.retriever.format_context,
            lambda q, c: build_prompt(q, c, self.prompt_template), budget,
        )
        if not results:
            return AnswerResult(INSUFFICIENT_EVIDENCE_MESSAGE, [], False, {})
        prompt = build_prompt(question, context, self.prompt_template)
        try:
            parsed = parse_answer_with_sources(self.generator.generate(prompt), results, question)
        except Exception as exc:
            raise AnswerGenerationError(exc, context, results) from exc
        timing_logger.info(
            "answer_timing retrieval_ms=%.1f generation_ms=%.1f total_ms=%.1f",
            (retrieved_at - started) * 1000,
            (time.perf_counter() - retrieved_at) * 1000,
            (time.perf_counter() - started) * 1000,
        )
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
