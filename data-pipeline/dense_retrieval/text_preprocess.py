"""Article preparation, text cleaning, and chunking for dense retrieval."""

from __future__ import annotations

import csv
from functools import lru_cache
import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Iterable

from transformers import AutoTokenizer

from .config import PipelineConfig
from legalrag.retrieval.normalization import normalize_khmer

from legalrag.retrieval.cleaning import (
    clean_line,
    clean_multiline_text,
    clean_title,
    number_value,
    remove_page_number_lines,
    unicode_clean,
)

NUM = r"[0-9០-៩]+"
ARTICLE_WORD = r"(?:" + NUM + r"|មួយ|ពីរ|បី|បួន|ប្រាំ(?:មួយ|ពីរ|បី|បួន|ប្រាំ)?)"
CHAPTER_RE = re.compile(r"^\s*(?:ផ្នែក\s*[:：]\s*)?ជំពូក\s*ទី\s*(" + NUM + r")\s*(?:[._៖:-]+)?\s*(.*)$")
SECTION_RE = re.compile(r"^\s*ផ្នែក\s*ទី\s*(" + NUM + r")\s*(?:[._៖:-]+)?\s*(.*)$")
ARTICLE_RE = re.compile(r"^\s*[\"“”]?\s*មាត្រា\s*(" + ARTICLE_WORD + r")(?:\s|[._៖:-]|$)", re.I)
ARTICLE_MARKER_RE = re.compile(r"^\s*\[START_ARTICLE\s*:\s*(" + NUM + r")\s*\]\s*$")
APPENDIX_RE = re.compile(r"^\s*(?:ឧបសម្ព័ន្ធ|តារាង|ទម្រង់គំរូ|គំរូសំណើ|បញ្ជីឯកសារ|សេចក្តីបន្ថែម)")
CLOSING_RE = re.compile(r"^\s*(?:ធ្វើនៅ.*ថ្ងៃទី|រាជធានីភ្នំពេញ.*ថ្ងៃទី|ព្រះហស្តលេខា(?:\s|$))")
LEGAL_FOOTER_RE = re.compile(r"(?:ត្រូវប្រកាសជាការប្រញាប់|ធ្វើនៅព្រះបរមរាជវាំង)")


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
    config: PipelineConfig,
    ocr_paths: list[Path] | None = None,
    extra_articles: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Parse OCR and core-law sources into normalized article records."""
    documents = load_documents(config.documents_csv)
    records: list[dict[str, Any]] = []
    paths = ocr_paths if ocr_paths is not None else list(config.ocr_dir.glob("*.txt"))
    for text_path in sorted(paths, key=lambda item: item.name):
        document_id = text_path.stem
        document = documents.get(document_id)
        if document is None:
            continue
        raw_text = text_path.read_text(encoding="utf-8-sig", errors="replace")
        preamble, articles, _chapters = parse_document(raw_text)
        if not articles:
            continue
        for index, article in enumerate(articles, start=1):
            text = normalize_khmer(article["text"])
            if not text:
                continue
            title = normalize_khmer(document.get("title", ""))
            article_number = article["article_number"]
            records.append({
                "article_id": f"{document_id}-article-{index}",
                "document_id": document_id,
                "article_number": article_number,
                "chapter_number": article.get("chapter_number"),
                "chapter_title": normalize_khmer(article.get("chapter_title", "")),
                "section_number": article.get("section_number"),
                "section_title": normalize_khmer(article.get("section_title", "")),
                "title": title,
                "document_type": normalize_khmer(document.get("document_type", "")),
                "domain": normalize_khmer(document.get("category", "")),
                "publication_date": document.get("publication_date", "") or document.get("publication_year", ""),
                "source_url": document.get("detail_url") or document.get("pdf_url", ""),
                "pdf_url": document.get("pdf_url", ""),
                "text_file": str(text_path),
                "preamble": normalize_khmer(preamble),
                "text": text,
                "search_text": normalize_khmer(f"{title}\n{article_number}\n{text}"),
                "normalization_version": "legal-cleaning-v1-khmer-normalization-v2",
            })
    records.extend(extra_articles or [])
    write_jsonl(config.article_path, records)
    return records

TOKENIZER_NAME = "BAAI/bge-m3"  # must match your embedding model
MAX_TOKENS = 450  # header + chunk

# Khmer vowels and signs that must stay with the previous character
DEPENDENT = {chr(c) for c in range(0x17B4, 0x17D4)} | {"\u17dd"}


@lru_cache(maxsize=1)
def _tokenizer():
    return AutoTokenizer.from_pretrained(TOKENIZER_NAME)


def _count(text: str) -> int:
    return len(_tokenizer().encode(text))


def _safe_cut(text: str, start: int, limit: int) -> int:
    """Cut at a space if possible, never inside a Khmer character cluster."""
    for i in range(limit, start + (limit - start) // 2, -1):
        if text[i - 1] in " \u200b":
            return i
    i = limit
    while i > start + 1 and (text[i] in DEPENDENT or text[i - 1] == "\u17d2"):
        i -= 1
    return i


def _split_units(body: str, budget: int, count) -> list[tuple[int, int]]:
    """Split only at source lines and Khmer sentence terminators."""
    units = []
    for match in re.finditer(r"[^។៕\n]+[។៕\n]*|[។៕\n]+", body):
        stack = [match.span()]
        while stack:
            s, e = stack.pop()
            if count(body[s:e]) > budget:
                raise ValueError("A single line/sentence exceeds the BGE-M3 token budget; cannot split without cutting a sentence")
            units.append((s, e))
    return units


def _chunk_spans(body: str, budget: int, count) -> list[tuple[int, int]]:
    """Keep short text whole; otherwise group units with 1-unit overlap."""
    if count(body) <= budget:
        return [(0, len(body))]
    spans, current = [], []
    for unit in _split_units(body, budget, count):
        if current and count(body[current[0][0] : unit[1]]) > budget:
            spans.append((current[0][0], current[-1][1]))
            current = current[-1:]  # overlap
            if count(body[current[0][0] : unit[1]]) > budget:
                current = []  # overlap won't fit
        current.append(unit)
    spans.append((current[0][0], current[-1][1]))
    return [(s, e) for s, e in spans if body[s:e].strip()]


def build_chunks(
    articles: list[dict[str, Any]], config: PipelineConfig
) -> list[dict[str, Any]]:
    """Article-first chunking: split only articles that exceed MAX_TOKENS."""
    chunks: list[dict[str, Any]] = []
    for article in articles:
        prefix = " | ".join(
            str(value)
            for value in [article.get("title"), article.get("article_number")]
            if value is not None and value != ""
        )
        body = clean_text(str(article["text"]).replace("\r\n", "\n").replace("\r", "\n"))
        if not body:
            continue

        count_with_header = lambda value: _count(clean_text(f"{prefix}\n{value}"))
        if count_with_header("") > MAX_TOKENS:
            raise ValueError(f"Article header exceeds {MAX_TOKENS} BGE-M3 tokens: {article['article_id']}")
        spans = _chunk_spans(body, MAX_TOKENS, count_with_header)

        for index, (start, end) in enumerate(spans, start=1):
            piece = body[start:end].strip()
            search_text = clean_text(f"{prefix}\n{piece}")
            chunks.append(
                {
                    "chunk_id": f"{article['article_id']}-chunk-{index}",
                    "article_id": article["article_id"],
                    "document_id": article["document_id"],
                    "article_number": article["article_number"],
                    "title": article["title"],
                    "domain": article.get("domain", ""),
                    "source_url": article["source_url"],
                    "pdf_url": article["pdf_url"],
                    "chunk_index": index,
                    "chunk_count": len(spans),
                    "char_start": start,
                    "char_end": end,
                    "page_number": article.get("page_number"),
                    "text": piece,
                    "search_text": search_text,
                }
            )

    return chunks
