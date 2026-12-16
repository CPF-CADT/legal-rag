"""Command line: build the BM25 index, search it, or explain one score."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from legalrag.config import PROJECT_ROOT

from .analyzer import TOKENIZERS, Analyzer
from .searcher import BM25Searcher, build_index


def main() -> None:
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--articles", type=Path, default=PROJECT_ROOT / "data" / "articles.clean.jsonl")
    shared.add_argument("--index-dir", type=Path, default=PROJECT_ROOT / "data" / "bm25")

    parser = argparse.ArgumentParser(prog="python -m legalrag.retrieval.bm25", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", parents=[shared], help="build the index")
    build.add_argument("--tokenizer", choices=TOKENIZERS, default="khmercut")
    build.add_argument("--no-context", action="store_true",
                       help="index article text only, without law title and article number")
    search = commands.add_parser("search", parents=[shared], help="search the index")
    search.add_argument("query")
    search.add_argument("--top-k", type=int, default=5)
    explain = commands.add_parser("explain", parents=[shared], help="show how one article scored")
    explain.add_argument("query")
    explain.add_argument("article_id")
    args = parser.parse_args()

    try:
        if args.command == "build":
            analyzer = Analyzer(tokenizer=args.tokenizer, include_context=not args.no_context)
            manifest = build_index(args.articles, args.index_dir, analyzer)
            print(f"Indexed {manifest['document_count']} articles, "
                  f"{manifest['vocabulary_size']} terms -> {args.index_dir}")
            return

        searcher = BM25Searcher(args.index_dir, args.articles)
        if args.command == "search":
            results = searcher.search(args.query, top_k=args.top_k)
            if not results:
                print("No matching articles.")
            for result in results:
                preview = " ".join(result["article_text"].split())[:100]
                print(f"{result['rank']}. {result['score']:.2f}  {result['title']}  "
                      f"| មាត្រា {result['article_number']}  [{result['article_id']}]\n   {preview}")
        else:
            rows = searcher.explain(args.query, args.article_id)
            print("term | tf | df | idf | partial score")
            for row in rows:
                print(f"{row['term']} | {row['tf']} | {row['df']} | {row['idf']:.3f} | {row['partial_score']:.3f}")
            print(f"total: {sum(row['partial_score'] for row in rows):.3f}")
    except (FileNotFoundError, ValueError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
