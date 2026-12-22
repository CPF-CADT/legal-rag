"""Zero-dependency HTTP server for the LegalRAG Ground Truth Annotation Studio.

Uses Python's standard library ThreadingHTTPServer so it runs reliably on any
Python 3.10+ environment (including Python 3.14) without external framework
dependencies.

Loads Cambodian legal books & articles from data/dense_retrieval/articles.jsonl
(enriched with codes.json & khmer_legals_source.csv) and persists ground-truth
annotations in JSONL format to data/judgement/appendix.json.
"""

from __future__ import annotations

import argparse
import csv
import json
import mimetypes
import os
import re
import socket
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

# Ensure consistent MIME types across Windows (registry quirks), macOS, and Linux
mimetypes.add_type("text/html", ".html")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("application/json", ".json")
mimetypes.add_type("image/svg+xml", ".svg")


def _configure_stdio_utf8() -> None:
    """Prevent UnicodeEncodeError on Windows legacy codepages (e.g. cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    """Cross-OS HTTP server that allows fast restarts on macOS/Linux and clean shutdown on Windows."""

    allow_reuse_address = True
    daemon_threads = True

PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATIC_DIR = Path(__file__).resolve().parent / "static"


def _project_path(env_name: str, default: Path) -> Path:
    """Resolve relative path overrides from the repository root on any OS."""
    value = os.getenv(env_name)
    if not value:
        return default
    path = Path(value).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


ARTICLES_PATH = _project_path(
    "LEGALRAG_ARTICLES_PATH", PROJECT_ROOT / "data" / "dense_retrieval" / "articles.jsonl"
)
CODES_META_PATH = PROJECT_ROOT / "data" / "legal_codes" / "source" / "codes.json"
CSV_META_PATH = PROJECT_ROOT / "data" / "khmer_legals_source.csv"
APPENDIX_PATH = _project_path(
    "LEGALRAG_APPENDIX_PATH", PROJECT_ROOT / "data" / "judgement" / "appendix.json"
)


def _clean_excerpt(text: str, max_len: int = 210) -> str:
    compact = re.sub(r"\s+", " ", (text or "")).strip()
    if len(compact) <= max_len:
        return compact
    return compact[: max_len - 1].rstrip() + "…"


def _article_rows(record: dict[str, Any]):
    """Yield flat article rows from either corpus JSONL layout."""
    if "document_id" in record and "article_id" in record:
        yield record
        return

    book_id = record.get("book_id")
    if not book_id:
        return
    book = {k: v for k, v in record.items() if k not in ("chapters", "articles")}

    def emit(article: dict[str, Any], chapter: dict[str, Any] | None = None,
             section: dict[str, Any] | None = None) -> dict[str, Any]:
        return {
            **book,
            "document_id": str(book_id),
            "article_id": article.get("article_id"),
            "article_number": article.get("number"),
            "chapter_number": chapter.get("number") if chapter else None,
            "chapter_title": chapter.get("title", "") if chapter else "",
            "section_number": section.get("number") if section else None,
            "section_title": section.get("title", "") if section else "",
            "text": article.get("text", ""),
        }

    for article in record.get("articles", []):
        yield emit(article)
    for chapter in record.get("chapters", []):
        for article in chapter.get("articles", []):
            yield emit(article, chapter)
        for section in chapter.get("sections", []):
            for article in section.get("articles", []):
                yield emit(article, chapter, section)


class CorpusStore:
    """In-memory index of books and articles for instant browsing and search."""

    def __init__(self, articles_path: Path = ARTICLES_PATH) -> None:
        self.articles_path = articles_path
        self.books: list[dict[str, Any]] = []
        self.books_by_id: dict[str, dict[str, Any]] = {}
        self.articles_by_doc: dict[str, list[dict[str, Any]]] = {}
        self.articles_by_id: dict[str, dict[str, Any]] = {}
        self.all_articles: list[dict[str, Any]] = []
        self.categories: list[dict[str, str]] = []
        self._load()

    def _load(self) -> None:
        codes_meta: dict[str, dict[str, Any]] = {}
        if CODES_META_PATH.exists():
            raw_codes = json.loads(CODES_META_PATH.read_text(encoding="utf-8"))
            for item in raw_codes:
                codes_meta[f"core-{item['id']}"] = item

        csv_meta: dict[str, dict[str, str]] = {}
        if CSV_META_PATH.exists():
            with CSV_META_PATH.open("r", encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    did = (row.get("document_id") or "").strip()
                    if did:
                        csv_meta[did] = row

        if not self.articles_path.exists():
            raise FileNotFoundError(f"Articles corpus not found at {self.articles_path}")

        doc_order: list[str] = []
        doc_chapters: dict[str, list[str]] = {}
        doc_chapters_seen: dict[str, set[str]] = {}
        doc_first_row: dict[str, dict[str, Any]] = {}

        with self.articles_path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                for row in _article_rows(json.loads(line)):
                    did = str(row.get("document_id") or "").strip()
                    aid = str(row.get("article_id") or "").strip()
                    if not did or not aid:
                        continue

                    if did not in self.articles_by_doc:
                        self.articles_by_doc[did] = []
                        doc_order.append(did)
                        doc_chapters[did] = []
                        doc_chapters_seen[did] = set()
                        doc_first_row[did] = row

                    chapter_title = (row.get("chapter_title") or "").strip()
                    if chapter_title and chapter_title not in doc_chapters_seen[did]:
                        doc_chapters_seen[did].add(chapter_title)
                        doc_chapters[did].append(chapter_title)

                    article = {
                        "article_id": aid,
                        "document_id": did,
                        "article_number": str(row.get("article_number") or ""),
                        "chapter_number": row.get("chapter_number"),
                        "chapter_title": chapter_title,
                        "section_number": row.get("section_number"),
                        "section_title": (row.get("section_title") or "").strip(),
                        "title": (row.get("title") or "").strip(),
                        "document_type": (row.get("document_type") or "").strip(),
                        "domain": (row.get("domain") or "").strip(),
                        "publication_date": str(row.get("publication_date") or "").strip(),
                        "source_url": (row.get("source_url") or "").strip(),
                        "pdf_url": (row.get("pdf_url") or "").strip(),
                        "text": (row.get("text") or "").strip(),
                    }
                    self.articles_by_doc[did].append(article)
                    self.articles_by_id[aid] = article
                    self.all_articles.append(article)

        cat_map: dict[str, str] = {}
        books: list[dict[str, Any]] = []

        for did in doc_order:
            articles = self.articles_by_doc[did]
            first = doc_first_row[did]
            core_info = codes_meta.get(did)
            csv_info = csv_meta.get(did)
            is_core = did.startswith("core-") or core_info is not None

            title = (
                (core_info.get("title") if core_info else None)
                or (first.get("title") or "").strip()
                or (csv_info.get("title") if csv_info else None)
                or did
            ).strip()

            category_en = "Core Legal Code" if is_core else (
                (csv_info.get("category") if csv_info else "") or first.get("domain") or "Cambodian Law"
            ).strip()
            category_kh = "ក្រមគោល" if is_core else (
                (csv_info.get("category_kh") if csv_info else "") or "ច្បាប់ និងបទប្បញ្ញត្តិ"
            ).strip()

            if category_en:
                cat_map[category_en] = category_kh

            if core_info and core_info.get("description"):
                description = core_info["description"].strip()
            else:
                first_text = articles[0]["text"] if articles else ""
                preamble_lines = [
                    ln.strip()
                    for ln in (first.get("preamble") or "").splitlines()
                    if ln.strip() and len(ln.strip()) > 25
                ]
                snippet = _clean_excerpt(first_text, 190) if len(first_text) >= 25 else ""
                if not snippet and preamble_lines:
                    snippet = _clean_excerpt(preamble_lines[-1], 190)
                if not snippet:
                    snippet = f"{category_kh} — ឯកសារច្បាប់លេខ {did} រួមមាន {len(articles)} មាត្រា។"
                description = snippet

            book = {
                "document_id": did,
                "title": title,
                "description": description,
                "is_core": is_core,
                "core_order": int(core_info["order"]) if core_info and core_info.get("order") else 999,
                "article_count": len(articles),
                "category": category_en,
                "category_kh": category_kh,
                "document_type": (first.get("document_type") or ("Core law" if is_core else "Law")).strip(),
                "domain": (first.get("domain") or "").strip(),
                "publication_date": (
                    str(first.get("publication_date") or "").strip()
                    or (csv_info.get("publication_year") if csv_info else "")
                    or ""
                ).strip(),
                "source": (core_info.get("source") if core_info else "ប្រភព៖ បណ្ណាល័យច្បាប់ NCDD"),
                "source_url": (first.get("source_url") or "").strip(),
                "pdf_url": (
                    (core_info.get("pdf_url") if core_info else None)
                    or (first.get("pdf_url") or "")
                    or (csv_info.get("pdf_url") if csv_info else "")
                ).strip(), # type: ignore
                "chapters": doc_chapters[did],
            }
            books.append(book)
            self.books_by_id[did] = book

        books.sort(key=lambda b: (0 if b["is_core"] else 1, b["core_order"], -b["article_count"], b["title"]))
        self.books = books
        self.categories = [
            {"id": k, "label": k, "label_kh": v}
            for k, v in sorted(cat_map.items(), key=lambda kv: (0 if kv[0] == "Core Legal Code" else 1, kv[0]))
        ]

    def query_book_articles(
        self, document_id: str, q: str = "", chapter: str = "", page: int = 1, page_size: int = 50
    ) -> dict[str, Any] | None:
        book = self.books_by_id.get(document_id)
        if not book:
            return None

        articles = self.articles_by_doc.get(document_id, [])
        if chapter:
            articles = [a for a in articles if a["chapter_title"] == chapter]

        query_clean = q.strip().lower()
        if query_clean:
            if query_clean.isdigit():
                exact = [a for a in articles if a["article_number"].lower() == query_clean]
                partial = [
                    a for a in articles
                    if a["article_number"].lower() != query_clean
                    and (
                        query_clean in a["article_number"].lower()
                        or query_clean in a["article_id"].lower()
                        or query_clean in a["text"].lower()
                    )
                ]
                articles = exact + partial
            else:
                articles = [
                    a for a in articles
                    if query_clean in a["article_id"].lower()
                    or query_clean in a["article_number"].lower()
                    or query_clean in a["chapter_title"].lower()
                    or query_clean in a["section_title"].lower()
                    or query_clean in a["text"].lower()
                ]

        page_size = max(1, min(page_size, 200))
        total = len(articles)
        total_pages = max(1, (total + page_size - 1) // page_size)
        page = max(1, min(page, total_pages))
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "book": book,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "chapters": book["chapters"],
            "articles": articles[start:end],
        }

    def search_articles(self, q: str, page: int = 1, page_size: int = 40) -> dict[str, Any]:
        query_clean = q.strip().lower()
        exact_id: list[dict[str, Any]] = []
        other_matches: list[dict[str, Any]] = []

        for a in self.all_articles:
            aid_l = a["article_id"].lower()
            if aid_l == query_clean:
                exact_id.append(a)
            elif (
                query_clean in aid_l
                or query_clean in a["article_number"].lower()
                or query_clean in a["title"].lower()
                or query_clean in a["chapter_title"].lower()
                or query_clean in a["text"].lower()
            ):
                other_matches.append(a)

        matches = exact_id + other_matches
        page_size = max(1, min(page_size, 100))
        total = len(matches)
        total_pages = max(1, (total + page_size - 1) // page_size)
        page = max(1, min(page, total_pages))
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "query": q,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "articles": matches[start:end],
        }


class AppendixStorage:
    """Thread-safe JSONL persistence for data/judgement/appendix.json."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()

    def _read_unlocked(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        raw = self.path.read_text(encoding="utf-8").strip()
        if not raw:
            return []
        if raw.startswith("["):
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return [r for r in parsed if isinstance(r, dict)]
        records: list[dict[str, Any]] = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    records.append(obj)
            except json.JSONDecodeError:
                continue
        return records

    def _write_unlocked(self, records: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        lines = [json.dumps(rec, ensure_ascii=False, separators=(",", ":")) for rec in records]
        content = ("\n".join(lines) + "\n") if lines else ""
        # Always write LF line endings so appendix.json is identical across Windows, macOS, and Linux
        with tmp_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        tmp_path.replace(self.path)

    def list_records(self) -> list[dict[str, Any]]:
        with self._lock:
            return self._read_unlocked()

    def export_jsonl(self) -> str:
        records = self.list_records()
        lines = [json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in records]
        return ("\n".join(lines) + "\n") if lines else ""

    def upsert(self, raw_payload: dict[str, Any]) -> tuple[str, dict[str, Any], int]:
        query_id = str(raw_payload.get("query_id") or "").strip()
        query_text = str(raw_payload.get("query") or "").strip()
        raw_judgments = raw_payload.get("judgments")

        if not query_id:
            raise ValueError("query_id is required")
        if not query_text:
            raise ValueError("query is required")
        if not isinstance(raw_judgments, list):
            raise ValueError("judgments must be a list")

        judgments: list[dict[str, Any]] = []
        for item in raw_judgments:
            if not isinstance(item, dict):
                raise ValueError("each judgment must be an object")
            aid = str(item.get("article_id") or "").strip()
            if not aid:
                raise ValueError("judgment.article_id is required")
            try:
                rel = int(item.get("relevance", 0))
            except (TypeError, ValueError) as exc:
                raise ValueError("judgment.relevance must be an integer") from exc
            if rel < 0:
                raise ValueError("judgment.relevance must be >= 0")
            judgments.append({"article_id": aid, "relevance": rel})

        payload = {
            "query_id": query_id,
            "query": query_text,
            "judgments": judgments,
        }

        with self._lock:
            records = self._read_unlocked()
            status = "created"
            for idx, existing in enumerate(records):
                if str(existing.get("query_id", "")) == query_id:
                    records[idx] = payload
                    status = "updated"
                    break
            else:
                records.append(payload)
            self._write_unlocked(records)
            return status, payload, len(records)

    def delete(self, query_id: str) -> tuple[bool, int]:
        with self._lock:
            records = self._read_unlocked()
            filtered = [r for r in records if str(r.get("query_id", "")) != query_id]
            if len(filtered) == len(records):
                return False, len(records)
            self._write_unlocked(filtered)
            return True, len(filtered)


def make_handler(corpus_store: CorpusStore, appendix_store: AppendixStorage) -> type[BaseHTTPRequestHandler]:
    class StudioHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args: Any) -> None: # type: ignore
            # Concise server log
            print(f"[GT-Studio] {self.address_string()} - {fmt % args}")

        def _send_bytes(
            self,
            status: int,
            body: bytes,
            content_type: str,
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, status: int, data: Any) -> None:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self._send_bytes(status, body, "application/json; charset=utf-8")

        def _send_file(self, path: Path) -> None:
            if not path.exists() or not path.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"detail": "File not found"})
                return
            mime, _ = mimetypes.guess_type(str(path))
            ctype = mime or "application/octet-stream"
            if ctype.startswith(("text/", "application/javascript")):
                ctype += "; charset=utf-8"
            self._send_bytes(HTTPStatus.OK, path.read_bytes(), ctype)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            def q_str(key: str, default: str = "") -> str:
                vals = qs.get(key)
                return vals[0] if vals else default

            def q_int(key: str, default: int) -> int:
                try:
                    return int(q_str(key, str(default)))
                except ValueError:
                    return default

            if path == "/" or path == "/index.html":
                self._send_file(STATIC_DIR / "index.html")
                return

            if path.startswith("/static/"):
                rel = path[len("/static/"):]
                target = (STATIC_DIR / rel).resolve()
                if STATIC_DIR.resolve() not in target.parents and target != STATIC_DIR.resolve():
                    self._send_json(HTTPStatus.FORBIDDEN, {"detail": "Forbidden"})
                    return
                self._send_file(target)
                return

            if path == "/api/books":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "total_books": len(corpus_store.books),
                        "total_articles": len(corpus_store.all_articles),
                        "categories": corpus_store.categories,
                        "appendix_path": _display_path(appendix_store.path),
                        "books": corpus_store.books,
                    },
                )
                return

            if path.startswith("/api/books/") and path.endswith("/articles"):
                raw_doc_id = path[len("/api/books/") : -len("/articles")]
                doc_id = unquote(raw_doc_id)
                result = corpus_store.query_book_articles(
                    document_id=doc_id,
                    q=q_str("q"),
                    chapter=q_str("chapter"),
                    page=q_int("page", 1),
                    page_size=q_int("page_size", 50),
                )
                if result is None:
                    self._send_json(HTTPStatus.NOT_FOUND, {"detail": f"Book not found: {doc_id}"})
                    return
                self._send_json(HTTPStatus.OK, result)
                return

            if path == "/api/articles/search":
                query_text = q_str("q").strip()
                if not query_text:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"detail": "Query parameter 'q' is required"})
                    return
                result = corpus_store.search_articles(
                    q=query_text,
                    page=q_int("page", 1),
                    page_size=q_int("page_size", 40),
                )
                self._send_json(HTTPStatus.OK, result)
                return

            if path.startswith("/api/articles/"):
                article_id = unquote(path[len("/api/articles/"):])
                article = corpus_store.articles_by_id.get(article_id)
                if not article:
                    self._send_json(HTTPStatus.NOT_FOUND, {"detail": f"Article not found: {article_id}"})
                    return
                self._send_json(HTTPStatus.OK, article)
                return

            if path == "/api/ground-truth":
                records = appendix_store.list_records()
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "file_path": _display_path(appendix_store.path),
                        "total": len(records),
                        "records": records,
                    },
                )
                return

            if path == "/api/ground-truth/download":
                body = appendix_store.export_jsonl().encode("utf-8")
                self._send_bytes(
                    HTTPStatus.OK,
                    body,
                    "application/json; charset=utf-8",
                    extra_headers={"Content-Disposition": 'attachment; filename="appendix.json"'},
                )
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"detail": f"Route not found: {path}"})

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/api/ground-truth":
                self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Route not found"})
                return

            try:
                length = int(self.headers.get("Content-Length", "0"))
                raw_body = self.rfile.read(length) if length > 0 else b"{}"
                payload = json.loads(raw_body.decode("utf-8"))
                status, saved, total = appendix_store.upsert(payload)
            except (json.JSONDecodeError, ValueError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"detail": str(exc)})
                return

            self._send_json(
                HTTPStatus.OK,
                {
                    "status": status,
                    "record": saved,
                    "total": total,
                    "file_path": _display_path(appendix_store.path),
                },
            )

        def do_DELETE(self) -> None:
            parsed = urlparse(self.path)
            if not parsed.path.startswith("/api/ground-truth/"):
                self._send_json(HTTPStatus.NOT_FOUND, {"detail": "Route not found"})
                return
            query_id = unquote(parsed.path[len("/api/ground-truth/"):])
            deleted, total = appendix_store.delete(query_id)
            if not deleted:
                self._send_json(HTTPStatus.NOT_FOUND, {"detail": f"Query ID not found: {query_id}"})
                return
            self._send_json(
                HTTPStatus.OK,
                {"status": "deleted", "query_id": query_id, "total": total},
            )

    return StudioHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8088,
    articles_path: Path = ARTICLES_PATH,
    appendix_path: Path = APPENDIX_PATH,
) -> ThreadingHTTPServer:
    corpus_store = CorpusStore(articles_path=articles_path)
    appendix_store = AppendixStorage(path=appendix_path)
    handler_cls = make_handler(corpus_store, appendix_store)
    return ReusableThreadingHTTPServer((host, port), handler_cls)


def _bind_server_with_fallback(
    host: str,
    preferred_port: int,
    articles_path: Path,
    appendix_path: Path,
    max_attempts: int = 10,
) -> ThreadingHTTPServer:
    last_err: OSError | None = None
    for offset in range(max_attempts):
        port = preferred_port + offset if preferred_port > 0 else 0
        try:
            return create_server(
                host=host,
                port=port,
                articles_path=articles_path,
                appendix_path=appendix_path,
            )
        except OSError as exc:
            last_err = exc
            if preferred_port == 0:
                raise
    raise OSError(f"Could not bind any port starting at {preferred_port}: {last_err}")


def main(argv: list[str] | None = None) -> None:
    _configure_stdio_utf8()

    parser = argparse.ArgumentParser(description="LegalRAG Ground Truth Studio (cross-OS web server)")
    parser.add_argument("--host", default=os.getenv("GT_STUDIO_HOST", "127.0.0.1"), help="Host to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=int(os.getenv("GT_STUDIO_PORT", "8088")), help="Port to bind (default: 8088)")
    parser.add_argument("--articles", type=Path, default=ARTICLES_PATH, help="Path to articles.jsonl")
    parser.add_argument("--appendix", type=Path, default=APPENDIX_PATH, help="Path to output appendix.json")
    parser.add_argument("--open", dest="open_browser", action="store_true", help="Open the UI in the default browser on startup")
    args = parser.parse_args(argv)

    server = _bind_server_with_fallback(
        host=args.host,
        preferred_port=args.port,
        articles_path=args.articles,
        appendix_path=args.appendix,
    )
    actual_port = server.server_address[1]
    browse_host = "127.0.0.1" if args.host in ("0.0.0.0", "::", "") else args.host
    url = f"http://{browse_host}:{actual_port}"

    print(f"LegalRAG Ground Truth Studio running at {url}")
    print(f"Articles corpus : {args.articles}")
    print(f"Output file     : {args.appendix}")
    print("Press Ctrl+C to stop.")

    if args.open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Ground Truth Studio...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
