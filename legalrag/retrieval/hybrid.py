"""Reciprocal-rank fusion across dense and BM25 article retrieval."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from legalrag.retrieval.bm25.retriever import BM25Retriever
from legalrag.retrieval.dense import DenseRetriever


class HybridRetriever:
    def __init__(
        self,
        dense: DenseRetriever,
        bm25: BM25Retriever,
        *,
        rrf_k: int = 60,
    ) -> None:
        if rrf_k < 1:
            raise ValueError("rrf_k must be positive")
        self.dense = dense
        self.bm25 = bm25
        self.rrf_k = rrf_k

    @classmethod
    def from_project_root(cls, project_root: Path, *, rrf_k: int = 60) -> "HybridRetriever":
        return cls(DenseRetriever(project_root), BM25Retriever(project_root), rrf_k=rrf_k)

    def load(self) -> None:
        self.dense.load()
        self.bm25.load()

    def filter_options(self) -> dict[str, list[str]]:
        return self.bm25.filter_options()

    def get_article(self, document_id: str, article_number: str):
        return self.bm25.get_article(document_id, article_number)

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 50,
        top_k: int = 5,
        filters: Any = None,
    ) -> list[dict[str, Any]]:
        if candidate_count < 1 or top_k < 1:
            raise ValueError("candidate_count and top_k must be positive")
        depth = max(candidate_count, top_k)
        dense_hits = self.dense.search(
            query, candidate_count=depth, top_k=depth, filters=filters
        )
        bm25_hits = self.bm25.search(
            query, candidate_count=depth, top_k=depth, filters=filters
        )

        dense_counts = Counter(self._article_key(hit) for hit in dense_hits)
        bm25_counts = Counter(self._article_key(hit) for hit in bm25_hits)
        fused: dict[str, dict[str, Any]] = {}
        for source, hits, own_counts, other_counts in (
            ("dense", dense_hits, dense_counts, bm25_counts),
            ("bm25", bm25_hits, bm25_counts, dense_counts),
        ):
            seen: set[str] = set()
            for rank, hit in enumerate(hits, start=1):
                article_key = self._article_key(hit)
                if own_counts[article_key] == 1 and other_counts[article_key] == 1:
                    fusion_key = article_key
                else:
                    # Keep repeated article numbers distinct instead of merging them by label.
                    fusion_key = f"{article_key}|record:{hit.get('article_id', rank)}"
                if fusion_key in seen:
                    continue
                seen.add(fusion_key)
                reciprocal_rank = 1.0 / (self.rrf_k + rank)
                entry = fused.setdefault(fusion_key, {
                    "rrf_score": 0.0,
                    "representative": hit,
                    "representative_source": source,
                    "representative_rank": rank,
                    "dense_similarity": None,
                    "bm25_score": None,
                    "matched_chunks": [],
                })
                entry["rrf_score"] += reciprocal_rank
                if source == "dense":
                    entry["dense_similarity"] = hit.get("best_similarity")
                    entry["matched_chunks"] = hit.get("matched_chunks", [])
                else:
                    entry["bm25_score"] = hit.get("score", hit.get("best_similarity"))
                if reciprocal_rank > 1.0 / (self.rrf_k + entry["representative_rank"]):
                    entry["representative"] = hit
                    entry["representative_source"] = source
                    entry["representative_rank"] = rank

        ranked = sorted(fused.items(), key=lambda item: (-item[1]["rrf_score"], item[0]))[:top_k]
        output = []
        for rank, (_key, entry) in enumerate(ranked, start=1):
            hit = dict(entry["representative"])
            hit.update({
                "rank": rank,
                "score": entry["rrf_score"],
                "best_similarity": entry["rrf_score"],
                "rrf_score": entry["rrf_score"],
                "dense_similarity": entry["dense_similarity"],
                "bm25_score": entry["bm25_score"],
                "matched_chunks": entry["matched_chunks"],
                "retrieval_backend": "hybrid",
            })
            hit.setdefault("answer_context", hit.get("article_text", ""))
            output.append(hit)
        return output

    @staticmethod
    def _article_key(hit: dict[str, Any]) -> str:
        document_id = str(hit.get("document_id", ""))
        article_number = str(hit.get("article_number", "")).strip()
        if document_id and article_number:
            return f"{document_id}|{article_number}"
        return str(hit.get("article_id", ""))

    @staticmethod
    def format_context(results: list[dict[str, Any]]) -> str:
        sections = []
        for result in results:
            sections.append("\n".join((
                f"ប្រភព {result['rank']}: {result.get('title', '')}",
                f"មាត្រា: {result.get('article_number', '')}",
                str(result.get("answer_context", result.get("article_text", ""))),
            )))
        return "\n\n---\n\n".join(sections)
