# TF-IDF pipeline

TF-IDF is an article-level lexical-search experiment. It is built from the final cleaned article corpus and is intended for comparison with BM25.

## Flow

```text
data/dense_retrieval/articles.jsonl
    -> shared Khmer tokenizer and stopword filtering
    -> TF-IDF term weights
    -> data/dense_retrieval/tfidf.sqlite3
    -> TFIDFRetriever.search(query)
    -> ranked legal articles
```

## Input

The only required input is `data/dense_retrieval/articles.jsonl`. It contains one cleaned legal article per JSON line. TF-IDF uses the article title, article number, chapter information, and article text. It does not run OCR or clean documents itself.

## Build

From the repository root, build the index with the project virtual environment:

```powershell
.\.venv\Scripts\python.exe data-pipeline/TF-IDF/pipeline.py
```

This creates `data/dense_retrieval/tfidf.sqlite3`. The file is generated runtime data and is ignored by Git. Rebuild it whenever `articles.jsonl` changes.

## Test

Use `data-pipeline/TF-IDF/build_tfidf_index.ipynb` for the build and smoke-test flow. Select the `.venv` kernel and run all cells in order.

The smoke test should return a ranked list for known corpus words such as:

```python
['តុលាការ', 'កិច្ចសន្យា', 'កម្មសិទ្ធិ', '78']
```

Each result shows the law title, article number, text preview, source URL, and `tfidf_score`. The score is a relative keyword similarity for the current query, not a percentage.

## Shared components with BM25

TF-IDF deliberately reuses:

- `data-pipeline/bm25/tokenizer.py` for Khmer normalization and tokenization;
- `data-pipeline/bm25/stopword-candidate.txt` for stopword filtering; and
- `data-pipeline/bm25/article_ids.py` for stable article IDs.

Using the same input and tokenizer makes BM25 and TF-IDF evaluation results comparable. The TF-IDF implementation is located in `data-pipeline/TF-IDF/`; see its [README](../data-pipeline/TF-IDF/README.md) for a beginner-friendly guide.
