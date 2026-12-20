"""Keep legal evidence inside a conservative model prompt budget."""

from __future__ import annotations

import re
from typing import Any, Callable


def prompt_budget(generator: Any) -> int:
    # UTF-8 bytes are a conservative proxy for byte-based model tokens.
    window = int(getattr(generator, "context_window", 8192))
    output = int(getattr(generator, "max_output_tokens", 512))
    return max(0, window - output - 1024)  # chat formatting and safety margin


def utf8_prefix(value: str, limit: int) -> str:
    return value.encode("utf-8")[:max(0, limit)].decode("utf-8", errors="ignore")


def passages(value: str, *, size: int = 1200, overlap: int = 180) -> list[str]:
    raw = value.encode("utf-8")
    if not raw:
        return []
    if len(raw) <= size:
        return [value]
    output = []
    step = size - overlap
    for start in range(0, len(raw), step):
        part = raw[start:start + size].decode("utf-8", errors="ignore").strip()
        if part:
            output.append(part)
        if start + size >= len(raw):
            break
    return output


def relevance(question: str, passage: str) -> int:
    def grams(value: str) -> set[str]:
        compact = re.sub(r"\s+", "", value.casefold())
        return {compact[i:i + 3] for i in range(max(0, len(compact) - 2))}

    return len(grams(question) & grams(passage))


def best_excerpt(question: str, article: dict[str, Any], limit: int) -> str:
    value = str(article.get("answer_context") or article.get("article_text") or "")
    ranked = sorted(enumerate(passages(value, size=max(240, limit), overlap=90)),
                    key=lambda pair: (-relevance(question, pair[1]), pair[0]))
    return utf8_prefix(ranked[0][1], limit) if ranked else ""


def pack_answer_passages(
    question: str,
    articles: list[dict[str, Any]],
    format_context: Callable[[list[dict[str, Any]]], str],
    build_prompt: Callable[[str, str], str],
    budget: int,
) -> tuple[list[dict[str, Any]], str]:
    """Return cited article rows with only the best passages in answer_context."""
    if not articles:
        return [], ""
    bare_rows = [{**article, "rank": rank, "answer_context": ""}
                 for rank, article in enumerate(articles, 1)]
    room = budget - len(build_prompt(question, format_context(bare_rows)).encode("utf-8"))
    if room <= 0:
        return [], ""
    chunk_size = min(1200, max(120, room // len(articles) - 20))
    overlap = min(180, chunk_size // 5)
    options = []
    for index, article in enumerate(articles):
        value = str(article.get("answer_context") or article.get("article_text") or "")
        for position, passage in enumerate(passages(value, size=chunk_size, overlap=overlap)):
            options.append((relevance(question, passage), index, position, passage))
    options.sort(key=lambda item: (-item[0], item[1], item[2]))
    first_by_article = []
    seen_articles = set()
    for option in options:
        if option[1] not in seen_articles:
            first_by_article.append(option)
            seen_articles.add(option[1])
    options = first_by_article + [option for option in options if option not in first_by_article]
    chosen: dict[int, list[str]] = {}
    for _, index, _, passage in options:
        candidate = {key: list(value) for key, value in chosen.items()}
        candidate.setdefault(index, []).append(passage)
        rows = [
            {**articles[i], "rank": rank, "answer_context": "\n".join(candidate[i])}
            for rank, i in enumerate(sorted(candidate), 1)
        ]
        context = format_context(rows)
        if len(build_prompt(question, context).encode("utf-8")) <= budget:
            chosen = candidate
    rows = [
        {**articles[i], "rank": rank, "answer_context": "\n".join(chosen[i]),
         "_answer_passages": chosen[i]}
        for rank, i in enumerate(sorted(chosen), 1)
    ]
    return rows, format_context(rows) if rows else ""
