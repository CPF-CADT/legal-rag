# TF-IDF search pipeline

This folder contains the TF-IDF search experiment for **Choun Rothanak and Chhun Siv Heng**. It uses the cleaned legal articles already in this project. It does **not** run OCR, clean PDFs, or create embeddings.

## Simple flow

```text
1. Cleaned articles.jsonl
       ->
2. Khmer tokenizer + stopword removal
       ->
3. TF-IDF index (tfidf.sqlite3)
       ->
4. Search query
       ->
5. Ranked legal articles
```

When a user searches for a word such as `តុលាការ` (court), TF-IDF finds articles that contain important matching words. Results with a higher TF-IDF score are stronger keyword matches for that one query.

## Files used in this pipeline

| File or folder | What it does |
| --- | --- |
| `data/dense_retrieval/articles.jsonl` | Input corpus. One cleaned legal article per line. This is the only required data input. |
| `data-pipeline/bm25/tokenizer.py` | Shared Khmer tokenizer, normalization, and stopword handling. TF-IDF uses this so its comparison with BM25 is fair. |
| `data-pipeline/bm25/stopword-candidate.txt` | Khmer stopword list used by the shared tokenizer. |
| `data-pipeline/TF-IDF/sqlite_index.py` | Reads articles, creates TF-IDF weights, and saves the SQLite index. |
| `data-pipeline/TF-IDF/pipeline.py` | Command-line entry point that builds the index. |
| `data-pipeline/TF-IDF/retriever.py` | Loads the TF-IDF index and searches it. |
| `data-pipeline/TF-IDF/build_tfidf_index.ipynb` | Easiest way to build, inspect, and test the pipeline. |
| `data/dense_retrieval/tfidf.sqlite3` | Generated TF-IDF search database. Do not edit it manually. |

## Before you start

Make sure this file exists:

```text
data/dense_retrieval/articles.jsonl
```

It must contain cleaned article records. For example, one line should look similar to this:

```json
{"document_id": "1", "article_number": 78, "title": "Law title", "text": "Article content"}
```

If you replace or edit `articles.jsonl`, build the TF-IDF index again.

## Build the TF-IDF database

Open PowerShell in the project root and run:

```powershell
.\.venv\Scripts\python.exe data-pipeline/TF-IDF/pipeline.py
```

Expected result:

```text
Indexed articles: ...
Built TF-IDF index: ...\data\dense_retrieval\tfidf.sqlite3
```

## Test search in the notebook

Open `build_tfidf_index.ipynb`, choose the project `.venv` kernel, and run its cells from top to bottom.

The smoke-test cell prints a readable result containing:

- the search query;
- the article number and law title;
- a short preview of the legal text;
- the TF-IDF score; and
- the original source link, when available.

Good test queries include:

```python
['ចរាចរណ៍', 'ព្រហ្មទណ្ឌ', 'កិច្ចសន្យា', 'កម្មករ', 'កម្មសិទ្ធិ', 'មរតក', '78']
```

`78` is useful because it should return Article 78 from one or more laws. Specific words such as `មរតក` are usually easier to judge than broad words such as `ច្បាប់`.

## How to read one result

```text
Result 1 — Article 78
Law title: ក្រមព្រហ្មទណ្ឌ
TF-IDF similarity: 0.352
Text preview: ...
```

This means the first-ranked result is Article 78 of the displayed law. `0.352` is a relative keyword-similarity score, not a percentage and not proof that the article answers the legal question. Compare scores only among results for the same query.

## Compare TF-IDF with BM25

Both methods use the same cleaned articles, Khmer tokenizer, stopwords, and article fields. The only difference is ranking:

| Method | Ranking approach |
| --- | --- |
| BM25 | Keyword ranking with term-frequency and document-length adjustments. |
| TF-IDF | Cosine similarity between the query's and article's keyword-weight vectors. |

To decide which is better, prepare judged queries with their correct article IDs and compare Hit@5, Recall@5, and MRR@3. See [docs/TF_IDF_PIPELINE.md](../../docs/TF_IDF_PIPELINE.md) for the short project-level pipeline reference.

## Common issue

If the notebook reports `No module named 'khmer_segmenter'`, restart the kernel and run the setup cell again. The TF-IDF retriever now falls back to normalized search without optional typo correction, so search can continue. Using the project `.venv` is still recommended.
