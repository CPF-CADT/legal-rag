"""Search the saved BM25S index and return the matching full articles."""

from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path
from typing import Any

from ..articles import ArticleRetriever, load_articles
from ..config import RetrievalConfig
from .index import ARTICLE_IDS_FILE, MANIFEST_FILE, SCHEMA_VERSION, corpus_sha256, index_lock
from .text_preprocessing import Analyzer

timing_logger = logging.getLogger("uvicorn.error")


class BM25Searcher(ArticleRetriever):
    """Search an existing BM25S index and return the matching full articles."""

    def __init__(self, project_root: Path) -> None:
        self.config = RetrievalConfig(project_root)
        self._articles = None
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
                if corpus_sha256(articles) != manifest["corpus_sha256"]:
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

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        candidate_count: int = 50,
        include_superseded: bool = False,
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
