# Search change evaluation

All questions used below have `verified: false`; treat these numbers as draft diagnostics, not a validated quality claim.

## Law and article router

The original 30-question set produced the same aggregate scores before and after the router. No question in that set matched the router syntax.

| State | Questions | Hit@3 | Hit@5 | Recall@10 | MRR | nDCG@10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before router | 30 | 0.6667 | 0.7333 | 0.8333 | 0.6817 | 0.7172 |
| After router | 30 | 0.6667 | 0.7333 | 0.8333 | 0.6817 | 0.7172 |

An explicit lookup case was then added (`q32`). Over all 32 questions using the same spelling map, disabling the router in a baseline wrapper and enabling it both scored Hit@3 0.6875, Hit@5 0.7500, Recall@10 0.8438, MRR 0.6807, and nDCG@10 0.7193. BM25 already ranked `1231-166` first for this exact query; the router returns it with `exact_match: true`.

## Spelling normalization

Compared on the same 31-question set, including misspelled query `q31` (`សំរាក`).

| State | Questions | Hit@3 | Hit@5 | Recall@10 | MRR | nDCG@10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before map | 31 | 0.6452 | 0.7419 | 0.8387 | 0.6677 | 0.7080 |
| After map | 31 | 0.6774 | 0.7419 | 0.8387 | 0.6704 | 0.7102 |

For `q31`, the relevant article moved from rank 4 to rank 3. The map is applied by the shared analyzer during both index building and query analysis, so rebuild the saved index after changing it.

## App backends

The BM25 app adapter preserves the direct BM25 search ranking on the 32-question set:

| State | Questions | Hit@3 | Hit@5 | Recall@10 | MRR | nDCG@10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before adapter (`BM25Searcher`) | 32 | 0.6875 | 0.7500 | 0.8438 | 0.6807 | 0.7193 |
| After adapter (`BM25Retriever`) | 32 | 0.6875 | 0.7500 | 0.8438 | 0.6807 | 0.7193 |

The hybrid RRF path is implemented, but could not be evaluated against this workspace's corpus: it has no `data/dense_retrieval/articles.jsonl` or local Chroma collection. All scores above use unverified judgments.
