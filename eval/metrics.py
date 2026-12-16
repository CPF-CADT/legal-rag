"""Evaluate article retrieval against eval/questions.jsonl relevance labels."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from legalrag.retrieval.bm25 import BM25Searcher


def load_questions(path: Path = ROOT / "eval" / "questions.jsonl") -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _gold_map(question: Mapping[str, Any]) -> dict[str, int]:
    gold: dict[str, int] = {}
    for item in question.get("relevant_articles", []):
        if isinstance(item, str):
            article_id, relevance = item, 1
        else:
            article_id = str(item.get("article_id") or
                             f"{item.get('document_id', '')}-{item.get('article_number', '')}")
            relevance = int(item.get("relevance", 1))
        if article_id and article_id != "-" and relevance > 0:
            gold[article_id] = max(gold.get(article_id, 0), relevance)
    return gold


def _result_id(result: Mapping[str, Any]) -> str:
    if result.get("document_id") is not None and result.get("article_number") is not None:
        return f"{result['document_id']}-{result['article_number']}"
    return str(result.get("article_id", ""))


def ndcg_at_k(ranked: list[str], relevance: Mapping[str, int], k: int = 10) -> float:
    def dcg(values: Iterable[int]) -> float:
        return sum((2**grade - 1) / math.log2(rank + 2)
                   for rank, grade in enumerate(values))

    actual = dcg(relevance.get(article_id, 0) for article_id in ranked[:k])
    ideal = dcg(sorted(relevance.values(), reverse=True)[:k])
    return actual / ideal if ideal else 0.0


def evaluate(retriever: Any, questions: list[dict[str, Any]], k: int = 10) -> dict[str, Any]:
    """Return aggregate metrics and missed-question rows for an object with search()."""
    if k < 10:
        raise ValueError("k must be at least 10 to report the requested metrics")
    rows: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    for position, question in enumerate(questions, start=1):
        gold = _gold_map(question)
        results = retriever.search(str(question["question"]), top_k=k)
        ranked = [_result_id(result) for result in results]
        ranks = [rank for rank, article_id in enumerate(ranked, start=1) if article_id in gold]
        first = min(ranks, default=None)
        hit10 = len(set(ranked[:10]) & set(gold))
        row = {
            "id": question.get("id", f"q{position:02d}"),
            "split": question.get("split", "unspecified"),
            "verified": bool(question.get("verified", False)),
            "hit@3": float(first is not None and first <= 3),
            "hit@5": float(first is not None and first <= 5),
            "recall@10": hit10 / len(gold) if gold else 0.0,
            "mrr": 1 / first if first is not None else 0.0,
            "ndcg@10": ndcg_at_k(ranked, gold, 10),
            "rank": first,
        }
        rows.append(row)
        if first is None or first > 10:
            failures.append({
                "id": row["id"], "split": row["split"],
                "question": question["question"],
                "expected": sorted(gold), "top10": ranked[:10],
            })

    metrics = ("hit@3", "hit@5", "recall@10", "mrr", "ndcg@10")
    means = {name: sum(row[name] for row in rows) / len(rows) if rows else 0.0
             for name in metrics}
    by_split = {}
    for split in sorted({row["split"] for row in rows}):
        subset = [row for row in rows if row["split"] == split]
        by_split[split] = {
            name: sum(row[name] for row in subset) / len(subset) for name in metrics
        }
    return {
        "question_count": len(rows),
        "verified_question_count": sum(row["verified"] for row in rows),
        "metrics": means,
        "by_split": by_split,
        "failures": failures,
        "failure_table": failures,
        "per_question": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=Path, default=ROOT / "eval" / "questions.jsonl")
    parser.add_argument("--articles", type=Path, default=ROOT / "data" / "articles.clean.jsonl")
    parser.add_argument("--index-dir", type=Path, default=ROOT / "data" / "bm25")
    args = parser.parse_args()
    report = evaluate(BM25Searcher(args.index_dir, args.articles), load_questions(args.questions))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
