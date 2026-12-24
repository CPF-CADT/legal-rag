"""Search the saved BM25S index and return the matching full articles."""

from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path
from typing import Any

from ..articles import ArticleRetriever, article_number_key, build_reverse_reference_index, load_articles
from ..config import RetrievalConfig
from .index import (
    ARTICLE_IDS_FILE,
    MANIFEST_FILE,
    REFERENCE_INDEX_FILE,
    REFERENCE_INDEX_SCHEMA_VERSION,
    SCHEMA_VERSION,
    corpus_sha256,
    index_lock,
)
from .text_preprocessing import Analyzer

timing_logger = logging.getLogger("uvicorn.error")


class BM25Searcher(ArticleRetriever):
    """Search an existing BM25S index and return the matching full articles."""

    def __init__(self, project_root: Path) -> None:
        self.config = RetrievalConfig(project_root)
        self._articles = None
        self._by_book_number: dict[tuple[str, str], dict[str, Any]] = {}
        self._cited_by: dict[tuple[str, str], list[dict[str, Any]]] = {}
        self._lock = threading.Lock()

    def load(self) -> None:
        with self._lock:
            if self._articles is not None:
                return

            import bm25s

            index_dir = self.config.bm25_path
            manifest_path = index_dir / MANIFEST_FILE
            if not manifest_path.is_file():
                raise FileNotFoundError(f"No BM25S index in {index_dir}. Run the BM25 build notebook.")
            with index_lock(index_dir):
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                if manifest.get("schema_version") != SCHEMA_VERSION:
                    raise ValueError("Unsupported BM25 index. Rebuild it with the BM25 build notebook.")

                articles = load_articles(self.config)
                current_corpus_hash = corpus_sha256(articles)
                if current_corpus_hash != manifest["corpus_sha256"]:
                    raise ValueError("Articles changed since the BM25S index was built. Rebuild it.")

                build_dir = index_dir / manifest["build_id"]
                article_ids = json.loads((build_dir / ARTICLE_IDS_FILE).read_text(encoding="utf-8"))
                if article_ids != list(articles) or len(article_ids) != manifest["document_count"]:
                    raise ValueError("BM25S article mapping is out of sync. Rebuild the index.")

                analyzer = Analyzer.from_config(
                    manifest["analyzer_config"], project_root=self.config.project_root
                )
                index = bm25s.BM25.load(build_dir, mmap=False)
                if index.scores["num_docs"] != len(article_ids):
                    raise ValueError("BM25S index size differs from its article mapping. Rebuild it.")

            self._index = index
            self._analyzer = analyzer
            self._article_ids = article_ids
            self._articles = articles
            by_book_number: dict[tuple[str, str], dict[str, Any]] = {}
            for article in articles.values():
                document_id = str(article.get("document_id", ""))
                by_book_number[(document_id, article_number_key(article.get("article_number")))] = article
            self._by_book_number = by_book_number
            self._cited_by = self._load_reverse_reference_index(
                index_dir / REFERENCE_INDEX_FILE, articles, current_corpus_hash
            )

    @staticmethod
    def _load_reverse_reference_index(
        path: Path, articles: dict[str, dict[str, Any]], expected_hash: str
    ) -> dict[tuple[str, str], list[dict[str, Any]]]:
        """Load a corpus-matched reference map, with a one-time legacy fallback."""
        index_data: dict[str, dict[str, list[str]]] | None = None
        if path.is_file():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                if (payload.get("schema_version") == REFERENCE_INDEX_SCHEMA_VERSION
                        and payload.get("corpus_sha256") == expected_hash
                        and isinstance(payload.get("cited_by"), dict)):
                    index_data = payload["cited_by"]
            except (OSError, json.JSONDecodeError, AttributeError):
                index_data = None
        if index_data is None:
            index_data = build_reverse_reference_index(articles)

        cited_by: dict[tuple[str, str], list[dict[str, Any]]] = {}
        for document_id, numbers in index_data.items():
            if not isinstance(numbers, dict):
                continue
            for number, article_ids in numbers.items():
                if not isinstance(article_ids, list):
                    continue
                matches = [articles[article_id] for article_id in article_ids if article_id in articles]
                if matches:
                    cited_by[(str(document_id), article_number_key(number))] = matches
        return cited_by

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        candidate_count: int = 50,
        include_superseded: bool = False,
        include_references: bool = True,
    ) -> list[dict[str, Any]]:
        """Clean and tokenize the query, rank it with BM25S, then resolve article IDs."""
        if top_k < 1 or candidate_count < 1:
            raise ValueError("top_k and candidate_count must be positive")

        started = time.perf_counter()
        self.load()
        loaded_at = time.perf_counter()
        articles = self._articles
        assert articles is not None
        tokens = self._analyzer.analyze(query)
        tokenized_at = time.perf_counter()

        def finish(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
            if include_references:
                results = self.expand_references(results, include_superseded=include_superseded)
            finished = time.perf_counter()
            timing_logger.info(
                "bm25_search_timing load_ms=%.1f tokenize_ms=%.1f retrieve_ms=%.1f "
                "total_ms=%.1f results=%d",
                (loaded_at - started) * 1000,
                (tokenized_at - loaded_at) * 1000,
                (finished - tokenized_at) * 1000,
                (finished - started) * 1000,
                len(results),
            )
            return results

        if not any(token in self._index.vocab_dict for token in tokens):
            return finish([])

        fetch_count = min(len(articles), max(top_k, candidate_count))
        while True:
            positions, scores = self._index.retrieve([tokens], k=fetch_count, show_progress=False)
            results = []
            for position, score in zip(positions[0], scores[0]):
                if score <= 0:
                    return finish(results)
                article = articles[self._article_ids[int(position)]]
                if not self._in_search_scope(article, include_superseded):
                    continue
                results.append({
                    **article,
                    "rank": len(results) + 1,
                    "article_text": article["text"],
                    "answer_context": article["text"],
                    "bm25_score": float(score),
                })
                if len(results) == top_k:
                    return finish(results)

            if fetch_count == len(articles):
                return finish(results)
            fetch_count = min(len(articles), fetch_count * 2)

    def expand_references(
        self, results: list[dict[str, Any]], *, include_superseded: bool = False
    ) -> list[dict[str, Any]]:
        """Place each cited article immediately after its citing result."""
        self.load()
        expanded: list[dict[str, Any]] = []
        mains_by_id = {str(row.get("article_id", "")): row for row in results}
        seen: set[str] = set()
        for main in results:
            main_id = str(main.get("article_id", ""))
            if main_id in seen:
                continue
            expanded.append(main)
            seen.add(main_id)
            document_id = str(main.get("document_id", ""))
            related: list[tuple[dict[str, Any], str]] = []
            related.extend(
                (target, "cited_by_main")
                for number in main.get("references", [])
                if (target := self._by_book_number.get((document_id, article_number_key(number)))) is not None
            )
            related.extend(
                (article, "cites_main")
                for article in self._cited_by.get((document_id, article_number_key(main.get("article_number"))), [])
            )
            for target, relation in related:
                target_id = str(target.get("article_id", "")) if target else ""
                if target is None or target_id in seen or not self._in_search_scope(target, include_superseded):
                    continue
                seen.add(target_id)
                matched = mains_by_id.get(target_id)
                source = matched or target
                expanded.append({
                    **source,
                    "rank": len(expanded) + 1,
                    "article_text": source["text"],
                    "answer_context": source["text"],
                    "is_reference": True,
                    "reference_relation": relation,
                    "bm25_rank": matched.get("rank") if matched else None,
                    "reference_to": main.get("article_id"),
                    "reference_to_article_number": main.get("article_number"),
                })
        return [{**row, "rank": rank} for rank, row in enumerate(expanded, start=1)]
