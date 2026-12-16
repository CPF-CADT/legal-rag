"""Inverted index and Okapi BM25 scoring. Uses only the standard library."""

from __future__ import annotations

import json
import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any


class InvertedIndex:
    """Map each token to the documents that contain it, with term frequencies."""

    def __init__(self) -> None:
        self.postings: dict[str, dict[str, int]] = {}
        self.document_lengths: dict[str, int] = {}

    @classmethod
    def from_tokens(cls, documents: Mapping[str, Sequence[str]]) -> "InvertedIndex":
        index = cls()
        for document_id, tokens in documents.items():
            index._add(str(document_id), tokens)
        return index

    def _add(self, document_id: str, tokens: Sequence[str]) -> None:
        if document_id in self.document_lengths:
            raise ValueError(f"Duplicate document ID: {document_id}")
        if any(not isinstance(token, str) or not token or any(char.isspace() for char in token)
               for token in tokens):
            raise ValueError("Tokens must be nonempty strings without whitespace")
        self.document_lengths[document_id] = len(tokens)
        for token, frequency in Counter(tokens).items():
            self.postings.setdefault(token, {})[document_id] = frequency

    @property
    def total_documents(self) -> int:
        return len(self.document_lengths)

    @property
    def average_document_length(self) -> float:
        return sum(self.document_lengths.values()) / self.total_documents if self.total_documents else 0.0

    def document_frequency(self, term: str) -> int:
        return len(self.postings.get(term, {}))

    def save(self, path: Path) -> None:
        payload = {"postings": self.postings, "document_lengths": self.document_lengths}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "InvertedIndex":
        payload = json.loads(path.read_text(encoding="utf-8"))
        index = cls()
        index.postings = payload["postings"]
        index.document_lengths = payload["document_lengths"]
        return index


class BM25:
    """Okapi BM25 with the always-positive (Lucene style) IDF."""

    def __init__(self, index: InvertedIndex, k1: float = 1.5, b: float = 0.75) -> None:
        if not math.isfinite(k1) or k1 < 0:
            raise ValueError("k1 must be finite and nonnegative")
        if not math.isfinite(b) or not 0 <= b <= 1:
            raise ValueError("b must be finite and between zero and one")
        self.index = index
        self.k1 = k1
        self.b = b
        self.average_length = index.average_document_length

    def idf(self, term: str) -> float:
        """ln(1 + (N - df + 0.5) / (df + 0.5)); zero for an empty index."""
        count = self.index.total_documents
        frequency = self.index.document_frequency(term)
        return math.log1p((count - frequency + 0.5) / (frequency + 0.5)) if count else 0.0

    def term_score(self, term: str, frequency: int, document_length: int) -> float:
        """Contribution of one occurrence of a query term."""
        if frequency == 0 or self.average_length == 0:
            return 0.0
        length_factor = 1 - self.b + self.b * document_length / self.average_length
        return self.idf(term) * frequency * (self.k1 + 1) / (frequency + self.k1 * length_factor)

    def scores(
        self,
        query_tokens: Iterable[str],
        candidate_ids: set[str] | None = None,
    ) -> dict[str, float]:
        """Score only documents that share a term with the query."""
        scores: dict[str, float] = {}
        for term, query_frequency in Counter(query_tokens).items():
            for document_id, frequency in self.index.postings.get(term, {}).items():
                if candidate_ids is not None and document_id not in candidate_ids:
                    continue
                value = self.term_score(term, frequency, self.index.document_lengths[document_id])
                scores[document_id] = scores.get(document_id, 0.0) + query_frequency * value
        return scores

    def contributions(self, query_tokens: Iterable[str], document_id: str) -> list[dict[str, Any]]:
        """Show tf, df, IDF and partial score of each query term for one document."""
        length = self.index.document_lengths[document_id]
        rows = []
        for term, query_frequency in Counter(query_tokens).items():
            frequency = self.index.postings.get(term, {}).get(document_id, 0)
            rows.append({
                "term": term,
                "query_frequency": query_frequency,
                "tf": frequency,
                "df": self.index.document_frequency(term),
                "idf": self.idf(term),
                "partial_score": query_frequency * self.term_score(term, frequency, length),
            })
        return rows
