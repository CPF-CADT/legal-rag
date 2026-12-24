"""Export the public library JSONL and its weighted BM25 postings."""

import argparse
import fcntl
import hashlib
import json
import math
import os
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory, TemporaryFile


ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "apps/public_legal_search/server"
TOKENIZER = Path(__file__).with_name("tokenize-public-corpus.mjs")
K1 = 1.5
B = 0.75
REFERENCE_INDEX_SCHEMA_VERSION = 1
KHMER_DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")


def article_number_key(value):
    text = str(value or "").strip().translate(KHMER_DIGITS)
    return str(int(text)) if text.isdecimal() else text


def article_references(article):
    values = article.get("references")
    if not isinstance(values, list):
        values = re.findall(r"(?:មាត្រា|article)\s*(?:ទី\s*)?([0-9០-៩]+)", article.get("text") or "", re.IGNORECASE)
    return list(dict.fromkeys(article_number_key(value) for value in values if article_number_key(value)))


def json_line(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"


def read_jsonl(path):
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def article_rows(record, chapter="", section=""):
    for article in record.get("articles") or []:
        number = article.get("number")
        if number is None:
            number = article.get("article_number")
        yield {
            "id": str(article.get("article_id") or ""),
            "number": str(number) if number is not None else "",
            "chapter": chapter,
            "section": section,
            "text": article.get("text"),
            "references": article_references(article),
        }


def article_order(article):
    # OCR IDs encode article position before grouping by chapter.
    parts = re.split(r"([0-9]+)", article["id"].lower())
    return [int(part) if index % 2 else part for index, part in enumerate(parts)]


def source_books(source):
    for record in read_jsonl(source):
        book_id = record.get("document_id")
        if book_id is None:
            book_id = str(record.get("book_id") or "")
        articles = list(article_rows(record))
        for chapter in record.get("chapters") or []:
            chapter_title = chapter.get("title") or ""
            articles.extend(article_rows(chapter, chapter_title))
            for section in chapter.get("sections") or []:
                articles.extend(article_rows(section, chapter_title, section.get("title") or ""))
        articles.sort(key=article_order)
        # OCR article ID suffixes record the source order before chapter grouping.
        prefix = f"{book_id}-article-"
        if articles and all(article["id"].startswith(prefix) and article["id"][len(prefix):].isdigit()
                            for article in articles):
            articles.sort(key=lambda article: int(article["id"][len(prefix):]))
        yield {
            "id": book_id,
            "title": record.get("title"),
            "category": record.get("category") or record.get("domain") or "",
            "scope": "core" if book_id.startswith("core-") else "other",
            "sourceUrl": record.get("source_url") or "",
            "pdfUrl": record.get("pdf_url") or "",
            "publicationDate": str(record.get("publication_date") or ""),
            "articles": articles,
        }


def select_books(books, approved):
    book_ids = set()
    article_ids = set()
    missing = set(approved or ())
    for book in books:
        selected = []
        for article in book["articles"]:
            article_id = article["id"]
            if approved is not None and article_id not in approved:
                continue
            key = article_id.lower()
            text = article["text"]
            if not key or key in article_ids or not isinstance(text, str) or not text.strip():
                raise ValueError(f"Article has a missing or duplicate ID or no text: {article_id!r}")
            if approved is not None and not any(
                "\u1780" <= char <= "\u17ff" and unicodedata.category(char).startswith("L")
                for char in text
            ):
                raise ValueError(f"Approved article has no Khmer text: {article_id}")
            article_ids.add(key)
            missing.discard(article_id)
            selected.append(article)
        if approved is not None and not selected:
            continue
        if not book["id"] or not book["title"] or book["id"] in book_ids or not selected:
            raise ValueError(f"Book has a missing or duplicate ID, no title or no articles: {book['id']!r}")
        book_ids.add(book["id"])
        yield {**book, "articles": selected}

    if missing:
        raise ValueError(f"Approved article IDs missing from the source: {', '.join(sorted(missing))}")


def build_postings(documents, stopwords, document_count):
    frequencies = defaultdict(list)
    lengths = []
    with TemporaryFile(mode="w+b") as tokens:
        documents.seek(0)
        run(["node", str(TOKENIZER), str(stopwords)], stdin=documents, stdout=tokens, check=True)
        tokens.seek(0)
        analyzer_version = json.loads(tokens.readline())
        for position, line in enumerate(tokens):
            words = json.loads(line)
            lengths.append(len(words))
            for term, frequency in Counter(words).items():
                frequencies[term].append((position, frequency))

    if len(lengths) != document_count or not frequencies:
        raise ValueError("The tokenizer did not produce a searchable corpus.")
    average_length = sum(lengths) / document_count
    length_norm = [K1 * (1 - B + B * length / average_length) for length in lengths]
    for term, entries in frequencies.items():
        idf = math.log1p((document_count - len(entries) + 0.5) / (len(entries) + 0.5))
        frequencies[term] = [(position, idf * count / (count + length_norm[position])) for position, count in entries]
    return analyzer_version, list(frequencies.items())


def build(mode, source, approved):
    destination = SERVER / "data"
    destination.mkdir(parents=True, exist_ok=True)
    stopwords = SERVER / "stopwords_km.txt"
    with TemporaryDirectory(dir=destination) as pending, TemporaryFile(mode="w+b") as documents:
        corpus = Path(pending) / "articles.jsonl"
        index = Path(pending) / "bm25-index.json"
        article_ids = []
        cited_by = {}
        corpus_hash = hashlib.sha256()
        books = read_jsonl(source) if mode == "sample" else source_books(source)
        with corpus.open("wb") as output:
            for book in select_books(books, approved):
                line = json_line(book).encode("utf-8")
                corpus_hash.update(line)
                output.write(line)
                for article in book["articles"]:
                    article_ids.append(article["id"])
                    for reference in article.get("references", []):
                        cited_by.setdefault(book["id"], {}).setdefault(reference, []).append(article["id"])
                    number = article.get("number")
                    text = " ".join((book["title"], f"មាត្រា {number}" if number else "",
                                     article.get("chapter", ""), article.get("section", ""), article["text"]))
                    documents.write(json_line(text).encode("utf-8"))

        if mode == "sample":
            corpus_hash = hashlib.sha256(source.read_bytes())
        analyzer_version, terms = build_postings(documents, stopwords, len(article_ids))
        with index.open("w", encoding="utf-8", newline="\n") as output:
            json.dump({
                "manifest": {
                    "schemaVersion": 1,
                    "analyzerVersion": analyzer_version,
                    "corpusSha256": corpus_hash.hexdigest(),
                    "stopwordsSha256": hashlib.sha256(stopwords.read_bytes()).hexdigest(),
                    "documentCount": len(article_ids),
                },
                "articleIds": article_ids,
                "terms": terms,
            }, output, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            output.write("\n")

        references = Path(pending) / "article-references.json"
        with references.open("w", encoding="utf-8", newline="\n") as output:
            json.dump({
                "schemaVersion": REFERENCE_INDEX_SCHEMA_VERSION,
                "corpusSha256": corpus_hash.hexdigest(),
                "citedBy": cited_by,
            }, output, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            output.write("\n")

        with (destination / ".build.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if mode != "sample":
                os.replace(corpus, destination / corpus.name)
                os.replace(references, destination / references.name)
            os.replace(index, destination / index.name)
    print(f"Indexed {len(article_ids)} {mode} articles in {destination.relative_to(ROOT)}.")


def build_public_index(mode="local", *, source=None, approved_ids=None):
    if mode not in {"local", "approved", "sample"}:
        raise ValueError("Choose local, approved, or sample mode.")
    if (mode == "approved") != (approved_ids is not None):
        raise ValueError("Provide an approved IDs file for approved mode only.")
    if mode == "sample" and source is not None:
        raise ValueError("Sample mode always uses the bundled articles.jsonl.")

    approved = None
    if approved_ids is not None:
        approved = {line.strip() for line in Path(approved_ids).read_text(encoding="utf-8").splitlines() if line.strip()}
        if not approved:
            raise ValueError("The approval list is empty.")

    if source is None:
        source = SERVER / "data/sample/articles.jsonl" if mode == "sample" else ROOT / "data/articles.jsonl"
    build(mode, Path(source), approved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("local", "approved", "sample"))
    parser.add_argument("--source", type=Path, help="Override the source for local or approved mode.")
    parser.add_argument("--approved-ids", type=Path, help="One approved article ID per line.")
    args = parser.parse_args()
    build_public_index(args.mode, source=args.source, approved_ids=args.approved_ids)


if __name__ == "__main__":
    main()
