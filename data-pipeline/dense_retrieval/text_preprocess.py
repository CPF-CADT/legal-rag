"""Article preparation, text cleaning, and chunking for dense retrieval."""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Callable, Iterable
import csv
from functools import lru_cache
import json
import math
from pathlib import Path
import re
from typing import Any
import unicodedata

from transformers import AutoTokenizer

try:
    import regex as unicode_regex
except ImportError:  # pragma: no cover - fallback for minimal environments
    unicode_regex = None

from legalrag.retrieval.cleaning import (
    clean_line,
    clean_multiline_text,
    clean_title,
    number_value,
    remove_page_number_lines,
    unicode_clean,
)
from legalrag.retrieval.normalization import normalize_khmer

NUM = r"[0-9០-៩]+"
ARTICLE_WORD = r"(?:" + NUM + r"|មួយ|ពីរ|បី|បួន|ប្រាំ(?:មួយ|ពីរ|បី|បួន|ប្រាំ)?)"
CHAPTER_RE = re.compile(r"^\s*(?:ផ្នែក\s*[:：]\s*)?ជំពូក\s*ទី\s*(" + NUM + r")\s*(?:[._៖:-]+)?\s*(.*)$")
SECTION_RE = re.compile(r"^\s*ផ្នែក\s*ទី\s*(" + NUM + r")\s*(?:[._៖:-]+)?\s*(.*)$")
ARTICLE_RE = re.compile(r"^\s*[\"“”]?\s*មាត្រា\s*(" + ARTICLE_WORD + r")(?:\s|[._៖:-]|$)", re.I)
ARTICLE_MARKER_RE = re.compile(r"^\s*\[START_ARTICLE\s*:\s*(" + NUM + r")\s*\]\s*$")
APPENDIX_RE = re.compile(r"^\s*(?:ឧបសម្ព័ន្ធ|តារាង|ទម្រង់គំរូ|គំរូសំណើ|បញ្ជីឯកសារ|សេចក្តីបន្ថែម)")
CLOSING_RE = re.compile(
    r"^\s*(?:ធ្វើនៅ.*ថ្ងៃទី|រាជធានីភ្នំពេញ.*ថ្ងៃទី|ភ្នំពេញ[\s,.]*ថ្ងៃ\s*ទី|"
    r"ព្រះហស្តលេខា(?:\s|$)|ច្បាប់នេះ\s*ត្រូវបាន\s*រដ្ឋសភា)"
)
LEGAL_FOOTER_RE = re.compile(r"ធ្វើនៅព្រះបរមរាជវាំង")


def _heading(pattern: re.Pattern[str], line: str):
    match = pattern.match(unicode_clean(line))
    return (number_value(match.group(1)), clean_title(match.group(2))) if match else None


def _article_number(value: str) -> int | str:
    number = number_value(value)
    return number if number is not None else value


def _remove_heading(lines: list[str]) -> list[str]:
    cleaned = [clean_line(x) for x in remove_page_number_lines(lines)]
    cleaned = [x for x in cleaned if x]
    if cleaned:
        cleaned[0] = re.sub(
            r'^\s*["“”]?\s*មាត្រា\s*' + ARTICLE_WORD + r'\s*(?:[._៖:-]+\s*)?',
            '', cleaned[0], count=1,
        ).strip()
        if not cleaned[0]:
            cleaned.pop(0)
    return cleaned


def parse_document(text: str) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse a legal source into preamble, article records, and chapters."""
    normalized = unicode_clean(text)
    normalized = re.sub(r"\[START_ARTICLE\s*:\s*(" + NUM + r")\s*\]", lambda m: f"\n[START_ARTICLE:{m.group(1)}]\n", normalized)
    if not ARTICLE_MARKER_RE.search(normalized):
        normalized = re.sub(
            r'(?m)^\s*(?=["“”]?\s*មាត្រា\s*(' + NUM + r')(?:\s|[._៖:-]|$))',
            lambda m: f"\n[START_ARTICLE:{m.group(1)}]\n", normalized,
        )
    lines = normalized.splitlines()
    preamble, articles, chapters = [], [], []
    chapter_number = chapter_title = section_number = section_title = None
    current = None
    appendix_started = False

    def save() -> None:
        nonlocal current
        if not current:
            return
        body_lines = _remove_heading(current["lines"])
        stop = next((i for i, line in enumerate(body_lines) if CLOSING_RE.match(line) or APPENDIX_RE.match(line) or LEGAL_FOOTER_RE.search(line)), None)
        if stop is not None:
            body_lines = body_lines[:stop]
        body = clean_multiline_text(body_lines)
        if body:
            articles.append({
                "article_number": current["article_number"],
                "text": body,
                "chapter_number": chapter_number,
                "chapter_title": chapter_title or "",
                "section_number": section_number,
                "section_title": section_title or "",
            })
        current = None

    for raw_line in lines:
        if appendix_started:
            continue
        line = raw_line.strip()
        chapter = _heading(CHAPTER_RE, line)
        section = _heading(SECTION_RE, line)
        article = ARTICLE_RE.match(line)
        marker = ARTICLE_MARKER_RE.match(line)
        if current and (CLOSING_RE.match(line) or APPENDIX_RE.match(line) or LEGAL_FOOTER_RE.search(line)):
            save()
            appendix_started = True
            continue
        if marker:
            save()
            current = {"article_number": _article_number(marker.group(1)), "lines": []}
        elif article:
            save()
            current = {"article_number": _article_number(article.group(1)), "lines": []}
        elif chapter:
            save()
            chapter_number, chapter_title = chapter
            section_number = section_title = None
        elif section:
            save()
            if chapter_number is None:
                chapter_number = None
                chapter_title = ""
            section_number, section_title = section
        elif current:
            current["lines"].append(raw_line)
        elif line:
            preamble.append(raw_line)
    save()
    return clean_multiline_text(preamble), articles, chapters


def clean_text(value: Any) -> str:
    value = unicodedata.normalize("NFC", str(value or ""))
    value = re.sub(r"[\u200b-\u200f\u2060\ufeff]", "", value)
    value = re.sub(r"[ \t\f\v]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records),
        encoding="utf-8",
    )


def load_documents(path: Path) -> dict[str, dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return {
            str(row["document_id"]).strip(): row
            for row in csv.DictReader(stream)
            if row.get("document_id")
        }


def prepare_articles(
    documents: dict[str, dict[str, str]], ocr_paths: Iterable[Path]
) -> list[dict[str, Any]]:
    """Parse the catalog's OCR files into normalized article records."""
    records: list[dict[str, Any]] = []
    for text_path in sorted(ocr_paths, key=lambda item: item.name):
        document_id = text_path.stem
        document = documents.get(document_id)
        if document is None:
            continue
        raw_text = text_path.read_text(encoding="utf-8-sig", errors="replace")
        preamble, articles, _chapters = parse_document(raw_text)
        if not articles:
            continue
        title = normalize_khmer(document.get("title", ""))
        category = normalize_khmer(document.get("category", ""))
        preamble = normalize_khmer(preamble)
        for index, article in enumerate(articles, start=1):
            text = normalize_khmer(article["text"])
            if not text:
                continue
            records.append({
                "article_id": f"{document_id}-article-{index}",
                "document_id": document_id,
                "article_number": article["article_number"],
                "chapter_number": article.get("chapter_number"),
                "chapter_title": normalize_khmer(article.get("chapter_title", "")),
                "section_number": article.get("section_number"),
                "section_title": normalize_khmer(article.get("section_title", "")),
                "title": title,
                "document_type": normalize_khmer(document.get("document_type", "")),
                "category": category,
                "domain": category,
                "publication_date": document.get("publication_date", "") or document.get("publication_year", ""),
                "source_url": document.get("source_url") or document.get("detail_url", ""),
                "pdf_url": document.get("pdf_url", ""),
                "preamble": preamble,
                "text": text,
            })
    return records


ARTICLE_THRESHOLD = 4096
MODEL_TOKEN_LIMIT = 8192
OVERLAP_RATIO = 0.25

# Khmer vowels and signs that must stay with the previous character
DEPENDENT = {chr(c) for c in range(0x17B4, 0x17D4)} | {"\u17dd"}


def _grapheme_ends(text: str, start: int, end: int) -> list[int]:
    """Return code-point offsets after complete Unicode/Khmer grapheme clusters."""
    value = text[start:end]
    if unicode_regex is not None:
        return [start + match.end() for match in unicode_regex.finditer(r"\X", value)]
    ends: list[int] = []
    for offset, char in enumerate(value):
        if offset and (unicodedata.combining(char) or char in DEPENDENT or value[offset - 1] == "\u17d2"):
            continue
        if offset:
            ends.append(start + offset)
    if value:
        ends.append(end)
    return ends


@lru_cache(maxsize=1)
def _tokenizer(model_name: str):
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    if not tokenizer.is_fast:
        raise RuntimeError("Article splitting requires the BGE-M3 fast tokenizer")
    return tokenizer


def _count(text: str, tokenizer) -> int:
    # The backend counts special tokens without warning on full articles.
    return len(tokenizer.backend_tokenizer.encode(text, add_special_tokens=True).ids)


def _balanced_halves(body: str, start: int, end: int, tokenizer) -> list[tuple[int, int]]:
    value = body[start:end]
    offsets = tokenizer.backend_tokenizer.encode(value, add_special_tokens=False).offsets
    token_count = len(offsets)
    if token_count < 2:
        raise ValueError("Cannot divide this text into two smaller chunks")
    # Two equal windows cover N tokens when each is N / (2 - overlap).
    window_size = math.ceil(token_count / (2 - OVERLAP_RATIO))
    second_token = max(1, token_count - window_size)
    first_token_end = min(window_size, token_count - 1)
    boundaries = [start, *_grapheme_ends(body, start, end)]
    second_start = boundaries[bisect_left(boundaries, start + offsets[second_token][0])]
    first_end = boundaries[bisect_left(boundaries, start + offsets[first_token_end - 1][1])]
    if not start < second_start <= first_end < end:
        raise ValueError("Cannot split this article at safe grapheme boundaries")
    return [(start, first_end), (second_start, end)]


def build_chunks(
    articles: list[dict[str, Any]], model_name: str, clean_for_embedding: Callable[[str], str]
) -> list[dict[str, Any]]:
    """Keep short articles whole and split long articles into overlapping windows."""
    tokenizer = _tokenizer(model_name)
    chunks: list[dict[str, Any]] = []
    for article in articles:
        body = clean_for_embedding(article["text"])
        if not body:
            continue
        header = " | ".join(
            str(value)
            for value in (article.get("title"), article.get("article_number"))
            if value is not None and value != ""
        )

        def embedding_text(start: int, end: int) -> str:
            return clean_for_embedding(f"{header}\n{body[start:end]}")

        if _count(embedding_text(0, len(body)), tokenizer) <= ARTICLE_THRESHOLD:
            spans = [(0, len(body))]
        else:
            pending = _balanced_halves(body, 0, len(body), tokenizer)
            spans = []
            while pending:
                start, end = pending.pop(0)
                if _count(embedding_text(start, end), tokenizer) <= MODEL_TOKEN_LIMIT:
                    spans.append((start, end))
                else:
                    pending[0:0] = _balanced_halves(body, start, end, tokenizer)

        for index, (start, end) in enumerate(spans, 1):
            search_text = embedding_text(start, end)
            token_count = _count(search_text, tokenizer)
            if token_count > MODEL_TOKEN_LIMIT:
                raise ValueError(f"Embedding input exceeds model limit for {article['article_id']}")
            chunks.append({
                "chunk_id": f"{article['article_id']}-chunk-{index}",
                "article_id": article["article_id"],
                "document_id": article["document_id"],
                "text": body[start:end].strip(),
                "search_text": search_text,
                "chunk_index": index,
                "chunk_count": len(spans),
                "search_char_start": start,
                "search_char_end": end,
                "token_count": token_count,
            })
    return chunks
