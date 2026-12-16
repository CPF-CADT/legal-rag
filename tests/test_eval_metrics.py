"""CLI import behavior for eval/metrics.py."""

import json
import os
import subprocess
import sys
from pathlib import Path

from legalrag.retrieval.bm25 import Analyzer, build_index


ROOT = Path(__file__).resolve().parents[1]


def test_metrics_script_runs_without_pythonpath(tmp_path):
    articles = tmp_path / "articles.jsonl"
    articles.write_text(json.dumps({
        "article_id": "doc-article-1",
        "document_id": "doc",
        "article_number": 1,
        "title": "Test Law",
        "text": "worker wages",
    }) + "\n", encoding="utf-8")
    questions = tmp_path / "questions.jsonl"
    questions.write_text(json.dumps({
        "id": "q1",
        "question": "worker",
        "relevant_articles": [{"document_id": "doc", "article_number": 1}],
    }) + "\n", encoding="utf-8")
    index_dir = tmp_path / "index"
    build_index(articles, index_dir, Analyzer(tokenizer="syllable_ngrams"))

    child_env = os.environ.copy()
    child_env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "eval" / "metrics.py"),
            "--questions", str(questions),
            "--articles", str(articles),
            "--index-dir", str(index_dir),
        ],
        cwd=tmp_path,
        env=child_env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["question_count"] == 1
