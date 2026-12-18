"""Online dense retriever with optional cross-encoder reranking.

This module loads an already-built ChromaDB collection. It does not process
OCR files, create chunks, or rebuild the index during a user request.
"""

from __future__ import annotations

import json
import os
import csv
from datetime import date
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.cleaning import clean_query
from legalrag.retrieval.search_cleaning import clean_search_text


class DenseRetriever:
    """Retrieve complete legal articles from the persisted BGE-M3 index."""

    def __init__(
        self,
        project_root: Path,
        config: RetrievalConfig | None = None,
    ) -> None:
        self.config = config or RetrievalConfig(project_root=project_root)
        self._collection: Any | None = None
        self._model: Any | None = None
        self._reranker: Any | None = None
        self._articles: dict[str, dict[str, Any]] | None = None
        self._load_lock = threading.Lock()
        self.recency_similarity_threshold = 0.01

    def _load(self) -> None:
        if self._collection is not None:
            return
        with self._load_lock:
            if self._collection is not None:
                return

            import chromadb
            from sentence_transformers import SentenceTransformer
            import torch

            chroma_host = os.getenv("CHROMA_HOST", "").strip()
            if not chroma_host and not self.config.chroma_path.exists():
                raise FileNotFoundError(
                    f"Dense index not found: {self.config.chroma_path}. "
                    "Run build_dense_index.ipynb first."
                )
            if not self.config.article_path.exists():
                raise FileNotFoundError(
                    f"Article metadata not found: {self.config.article_path}. "
                    "Run build_dense_index.ipynb first."
                )

            if chroma_host:
                client = chromadb.HttpClient(
                    host=chroma_host,
                    port=int(os.getenv("CHROMA_PORT", "8000")),
                    ssl=os.getenv("CHROMA_SSL", "false").lower() == "true",
                )
            else:
                client = chromadb.PersistentClient(path=str(self.config.chroma_path))

            collection = client.get_collection(self.config.collection_name)
            device = "mps" if torch.backends.mps.is_available() else "cpu"
            model = SentenceTransformer(self.config.model_name, device=device)
            articles = self._load_articles()
            reranker = None
            if self.config.rerank_enabled:
                from sentence_transformers import CrossEncoder

                reranker = CrossEncoder(
                    self.config.reranker_model,
                    device=device,
                    max_length=self.config.reranker_max_length,
                )

            self._model = model
            self._articles = articles
            self._reranker = reranker
            # Publish the ready collection after all components have loaded.
            self._collection = collection

    def load(self) -> None:
        """Load model weights, collection, and article metadata into memory."""
        self._load()

    @staticmethod
    def _in_search_scope(article: dict[str, Any], include_superseded: bool) -> bool:
        return include_superseded or article.get("legal_status") != "superseded"

    def filter_options(self, *, include_superseded: bool = False) -> dict[str, list[str]]:
        """Return filter values for the selected search scope."""
        self._load()
        articles = [
            article for article in (self._articles or {}).values()
            if self._in_search_scope(article, include_superseded)
        ]
        return {
            "titles": sorted({str(article.get("title", "")).strip() for article in articles if article.get("title")}),
            "chapters": sorted({str(article.get("chapter_number", "")).strip() for article in articles if article.get("chapter_number")}),
            "articles": sorted({str(article.get("article_number", "")).strip() for article in articles if article.get("article_number")}),
        }

    def get_article(self, document_id: str, article_number: str) -> tuple[dict[str, Any], str | None, str | None] | None:
        """Read an exact article and its neighbors from the loaded corpus."""
        self._load()
        siblings = [article for article in (self._articles or {}).values()
                    if str(article.get("document_id", "")) == document_id]
        for index, article in enumerate(siblings):
            if str(article.get("article_number", "")).strip() == article_number.strip():
                previous = str(siblings[index - 1].get("article_number", "")) if index else None
                following = str(siblings[index + 1].get("article_number", "")) if index + 1 < len(siblings) else None
                return article, previous, following
        return None

    def _load_articles(self) -> dict[str, dict[str, Any]]:
        articles: dict[str, dict[str, Any]] = {}
        documents: dict[str, dict[str, str]] = {}
        if self.config.documents_csv.exists():
            with self.config.documents_csv.open("r", encoding="utf-8-sig", newline="") as stream:
                documents = {
                    str(row.get("document_id", "")).strip(): row
                    for row in csv.DictReader(stream)
                }
        for line in self.config.article_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            if "article_id" in record:
                flattened = [record]
            else:
                # The preprocessing notebook stores books with articles nested
                # under books, chapters, and sections. Flatten these records to
                # the same shape used by the dense retriever and evaluator.
                flattened = []

                def add_items(book, items, chapter=None, section=None):
                    for item in items or []:
                        flattened.append({
                            "article_id": item["article_id"],
                            "document_id": str(book.get("book_id", book.get("document_id", ""))),
                            "article_number": item.get("number", item.get("article_number", "")),
                            "title": book.get("title", ""),
                            "domain": book.get("domain", book.get("category", "")),
                            "source_url": book.get("source_url", ""),
                            "pdf_url": book.get("pdf_url", ""),
                            "publication_date": book.get("publication_date", ""),
                            "legal_status": book.get("legal_status", ""),
                            "chapter_number": chapter.get("number") if chapter else None,
                            "chapter_title": chapter.get("title", "") if chapter else "",
                            "section_number": section.get("number") if section else None,
                            "section_title": section.get("title", "") if section else "",
                            "text": item.get("text", ""),
                        })

                add_items(record, record.get("articles", []))
                for chapter in record.get("chapters", []):
                    add_items(record, chapter.get("articles", []), chapter=chapter)
                    for section in chapter.get("sections", []):
                        add_items(record, section.get("articles", []), chapter=chapter, section=section)

            for article in flattened:
                document_id = str(article.get("document_id", "")).strip()
                document = documents.get(document_id, {})
                if document_id.startswith("core-") and not article.get("source_url"):
                    article["source_url"] = "https://www.khmerlawcode.com/"
                if not article.get("publication_date"):
                    article["publication_date"] = document.get("publication_date") or document.get("publication_year", "")
                catalog_status = (document.get("legal_status") or "").strip()
                article["legal_status"] = (catalog_status or article.get("legal_status") or "").strip().lower()
                article_id = str(article["article_id"])
                articles[article_id] = article
        return articles

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 50,
        rerank_article_count: int = 20,
        top_k: int = 5,
        include_superseded: bool = False,
        on_candidates: Callable[[list[str]], None] | None = None,
    ) -> list[dict[str, Any]]:
        """Find article candidates through chunks and rerank their complete text.

        candidate_count sets the initial chunk fetch size. Fetch more chunks
        when needed to find rerank_article_count distinct indexed articles.
        Long articles are scored in overlapping windows using their best score.
        Use include_superseded for historical research. on_candidates receives
        the article IDs selected for reranking, in dense similarity order.
        """
        self._load()
        if self._model is None or self._collection is None:
            raise RuntimeError("Dense retriever did not finish loading")
        if not query or not query.strip():
            raise ValueError("Query must not be empty")
        if top_k < 1 or candidate_count < 1 or rerank_article_count < top_k:
            raise ValueError("Counts must be positive and rerank_article_count must be at least top_k")

        by_article: dict[str, dict[str, Any]] = {}
        cleaning_settings = json.loads((self._collection.metadata or {}).get("search_cleaning", "{}"))
        embedding_query = clean_search_text(clean_query(query), cleaning_settings)
        if not embedding_query:
            raise ValueError("Query is empty after search cleaning")
        query_vector = self._model.encode(
            [embedding_query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )[0]
        total_chunks = self._collection.count()
        if total_chunks == 0:
            if on_candidates is not None:
                on_candidates([])
            return []
        articles = self._articles or {}

        def eligible(article_id: str) -> bool:
            article = articles.get(article_id)
            return article is not None and self._in_search_scope(article, include_superseded)

        fetch_count = min(total_chunks, max(candidate_count, rerank_article_count))
        while True:
            result = self._collection.query(
                query_embeddings=[query_vector.tolist()],
                n_results=fetch_count,
                include=["documents", "metadatas", "distances"],
            )
            unique_articles = {
                str((metadata or {}).get("article_id") or chunk_id)
                for chunk_id, metadata in zip(result["ids"][0], result["metadatas"][0])
                if eligible(str((metadata or {}).get("article_id") or chunk_id))
            }
            if len(unique_articles) >= rerank_article_count or fetch_count == total_chunks:
                break
            fetch_count = min(total_chunks, fetch_count * 2)
        for index, chunk_id in enumerate(result["ids"][0]):
            metadata = result["metadatas"][0][index] or {}
            article_id = str(metadata.get("article_id") or chunk_id)
            if not eligible(article_id):
                continue
            distance = float(result["distances"][0][index])
            matches = by_article.setdefault(article_id, {"matches": []})["matches"]
            existing = next((match for match in matches if match["chunk_id"] == chunk_id), None)
            match = {
                "chunk_id": chunk_id,
                "text": result["documents"][0][index] or "",
                "distance": distance,
                "similarity": 1.0 - distance,
            }
            if existing is None:
                matches.append(match)
            elif distance < existing["distance"]:
                existing.update(match)

        ranked = sorted(
            by_article.items(),
            key=lambda item: min(match["distance"] for match in item[1]["matches"]),
        )
        if on_candidates is not None:
            on_candidates([article_id for article_id, _ in ranked[:rerank_article_count]])
        if self._reranker is not None and ranked:
            ranked = ranked[:rerank_article_count]
            pairs, article_ids = [], []
            tokenizer = self._reranker.tokenizer
            cleaned_query = clean_query(query)
            query_length = len(tokenizer.encode(cleaned_query, add_special_tokens=False))
            passage_budget = self.config.reranker_max_length - query_length - tokenizer.num_special_tokens_to_add(pair=True)
            if passage_budget < 2:
                raise ValueError("Query leaves insufficient space for article reranking")
            for article_id, grouped in ranked:
                article = (self._articles or {})[article_id]
                text = f"{article.get('title', '')} | {article.get('article_number', '')}\n{article.get('text', '')}"
                # Overflow windows cover the complete article, including its ending.
                encoded = tokenizer(
                    cleaned_query, text, max_length=self.config.reranker_max_length,
                    truncation="only_second", stride=min(128, passage_budget // 4),
                    return_overflowing_tokens=True, return_offsets_mapping=True,
                )
                for window_index, offsets in enumerate(encoded["offset_mapping"]):
                    article_offsets = [
                        offset for offset, sequence in zip(offsets, encoded.sequence_ids(window_index))
                        if sequence == 1 and offset[1] > offset[0]
                    ]
                    if article_offsets:
                        pairs.append((cleaned_query, text[article_offsets[0][0]:article_offsets[-1][1]]))
                        article_ids.append(article_id)
            scores = self._reranker.predict(
                pairs, batch_size=self.config.reranker_batch_size, show_progress_bar=False,
            )
            article_scores = {}
            for article_id, score in zip(article_ids, scores):
                article_scores[article_id] = max(article_scores.get(article_id, float("-inf")), float(score))
            for article_id, grouped in ranked:
                grouped["reranker_score"] = article_scores[article_id]
            ranked.sort(key=lambda item: item[1]["reranker_score"], reverse=True)
        else:
            ranked = self._apply_recency_tiebreaker(ranked)
        output: list[dict[str, Any]] = []
        for rank, (article_id, grouped) in enumerate(ranked[:top_k], start=1):
            article = (self._articles or {}).get(article_id, {})
            matches = sorted(grouped["matches"], key=lambda match: match["distance"])
            best_similarity = max(match["similarity"] for match in matches)
            output.append(
                {
                    "rank": rank,
                    "article_id": article_id,
                    "title": article.get("title", ""),
                    "article_number": article.get("article_number", ""),
                    "chapter_number": article.get("chapter_number", "") or "",
                    "chapter_title": article.get("chapter_title", "") or "",
                    "document_id": article.get("document_id", ""),
                    "publication_date": article.get("publication_date", ""),
                    "answer_context": article.get("text", ""),
                    "article_text": article.get("text", ""),
                    "best_similarity": best_similarity,
                    "reranker_score": grouped.get("reranker_score"),
                    "matched_chunks": matches[:2],
                    "source_url": article.get("source_url", ""),
                    "pdf_url": article.get("pdf_url", ""),
                }
            )
        return output

    @staticmethod
    def _publication_date(article: dict[str, Any]) -> date | None:
        value = str(article.get("publication_date", "") or "").strip()
        for fmt, length in (("%Y-%m-%d", 10), ("%Y-%m", 7), ("%Y", 4)):
            try:
                from datetime import datetime
                return datetime.strptime(value[:length], fmt).date()
            except ValueError:
                continue
        return None

    def _apply_recency_tiebreaker(self, ranked: list[tuple[str, dict[str, Any]]]):
        """Prefer newer laws only inside the top semantic-relevance band."""
        if not ranked:
            return ranked
        scored = [
            (article_id, grouped, 1.0 - min(match["distance"] for match in grouped["matches"]),
             self._publication_date((self._articles or {}).get(article_id, {})))
            for article_id, grouped in ranked
        ]
        best_similarity = scored[0][2]
        threshold = best_similarity - self.recency_similarity_threshold
        return [
            (article_id, grouped)
            for article_id, grouped, _similarity, _published in sorted(
                scored,
                key=lambda item: (
                    item[2] < threshold,
                    -(item[3].toordinal() if item[2] >= threshold and item[3] else 0),
                    -item[2],
                ),
            )
        ]

    @staticmethod
    def format_context(results: list[dict[str, Any]]) -> str:
        """Format retrieved articles as context for an answer-generation model."""
        sections = []
        for result in results:
            sections.append(
                "\n".join(
                    [
                        f"ប្រភព {result['rank']}: {result['title']}",
                        f"មាត្រា: {result['article_number']}",
                        result["answer_context"],
                    ]
                )
            )
        return "\n\n---\n\n".join(sections)
