# Dense retrieval evaluation error analysis

**Both the system and the judgment set affect the scores.** The largest measured loss occurs during candidate retrieval. Reranking also reduced Recall@5 and nDCG@5 against the recorded judgments when compared with the saved dense candidate order. The judgments contain out-of-scope articles, duplicate provisions, and missing labels, so the measured differences depend on how relevance was annotated.

## What the 47-query run shows

I compared `data/dense_retrieval/evaluation_results.json` with `data/jude.json`, the prepared article corpus, the Chroma collection, and the legal-status catalog. Metrics in the table are macro averages. The dense baseline uses the order of the saved candidate IDs before reranking. The application's reranker-disabled path also applies a recency tie-breaker, so its scores may differ from this baseline.

| Metric | Dense order | After reranking | Change |
| --- | ---: | ---: | ---: |
| Precision@3 | 43.97% | 35.46% | −8.51 pp |
| Recall@3 | 46.78% | 42.44% | −4.34 pp |
| nDCG@3 | 0.5079 | 0.4492 | −0.0587 |
| Precision@5 | 33.19% | 28.94% | −4.26 pp |
| Recall@5 | 55.99% | 51.48% | −4.51 pp |
| nDCG@5 | 0.5261 | 0.4849 | −0.0413 |

- **Candidate retrieval.** All 139 judged query–article pairs reference indexed articles. The dense top 20 included 96 of those pairs and missed 43. Nine queries had no judged hit in the candidate pool. Macro Candidate Recall@20 was **66.58%**.
- **Final ranking.** The final top five kept 68 of the 96 candidate hits. At the same cutoff, reranking reduced Recall@5 on 11 queries, improved it on five, and left it equal on 31. Even a perfect ordering of the saved candidates would reach at most **65.47% macro Recall@5** under these labels because some queries have more than five relevant candidates.
- **Judgment coverage.** The evaluator assigns zero gain to unjudged results. That affected 167 of 235 top-five positions. This count includes both irrelevant results and potentially relevant articles. Determining how many labels are missing requires reviewing the article text.

## Examples from the run

| Query | What happened | Diagnosis |
| --- | --- | --- |
| 1 · Annual leave during probation | The highest-graded article ranked first. Four of five labels appeared in the final five. Unjudged Article 169 addresses how service time is counted, while the missed Article 73 covers probation length. | The core provision was found. Review the relative grades of the supporting articles. |
| 3 · Guarantor liability | Civil Code Articles 900 and 904 were indexed but absent from the dense top 20. Both lower-graded articles that made the candidate pool reached the final five. | Candidate retrieval missed the strongest evidence. |
| 9 · Forced resignation | The grade-3 Labor Law article fell from dense rank 1 to final rank 5, behind narrower results about staff representatives and layoffs. Three other judgments never reached the candidates. | Both candidate retrieval and ranking contributed. |
| 10 · Counterfeit plates | The two directly relevant 2015 provisions ranked first and second. The benchmark also expected a 2007 provision that the catalog marks superseded. The unjudged rank-3 article explicitly mentions counterfeit plates. | The labels mix legal scope and omit potentially useful supporting evidence. |
| 16 · Employer liability for employee conduct | The only label, Civil Code Article 744, addresses non-property damages. Article 747 directly addresses employer liability in the corpus and reached the candidate pool, but it was unjudged and missed the final five. | A missing direct judgment and a ranking miss occur on the same query. |
| 20 · Apprehended suspect | Two IDs contain identical text for Criminal Procedure Code Article 87 and took the first two ranks. Both received full credit. | Duplicate copies inflate measured coverage. Group verified equivalent copies under one canonical provision. |
| 22 · Self-defense | Both judged articles entered the top 20, but neither made the final five. The first result concerns defending a civil claim. | Final ranking confused similar wording across different legal concepts. |
| 29 · Witness summons | Unjudged rank-1 Criminal Code Article 538 addresses failure to appear. Unjudged rank-5 Criminal Procedure Code Article 179 addresses appearance and testimony in its stated setting. The label set also lists two versions of Article 296. | Review direct unjudged evidence and duplicate labels before attributing the full score loss to ranking. |
| 35 · Constitutional rights | The expected Article 31 ranked first, but three historical-constitution results occupied ranks 2–4. Rank-5 Article 36 of the indexed current constitution was unjudged. | The metric gave full recall while the output still mixed historical and current material. Historical records had catalog status `unknown`, which the current-law filter permits. |
| 37 · Divorce procedure | Civil Code Article 982 ranked third. Ranks 4 and 5 were two copies of Civil Procedure Code Article 10, which Article 982 expressly cites. Neither copy was judged for this query. | Review Article 10 as supporting evidence and count equivalent copies once. |

The current-law filter excluded four indexed judgments marked `superseded` across queries 10, 15, and 43. Recomputing the same run after excluding only those four judgments raises macro Candidate Recall@20 from **66.58% to 67.82%** and Recall@5 from **51.48% to 52.72%**. The scope mismatch explains part of the shortfall. The total effect of missing or weak labels requires a relevance review.

## Next evaluation

1. Freeze a reviewed judgment set. Pool dense and reranked results for review, add directly relevant provisions, group equivalent copies, and align eligibility with current-law mode. Keep the original scores alongside the rescored results.
2. Compare dense order and reranked order on the same candidate lists using the reviewed judgments. If comparing application configurations, include the actual reranker-disabled path with its recency tie-breaker as a separate baseline.
3. Measure Candidate Recall@20 and @50 on the same reviewed set. Use the clear candidate misses, such as query 3, to check whether a larger pool recovers the core articles. Use query 22 to check whether ranking promotes direct evidence that already reaches the pool.

## Judgment review and catalog cleanup

The review updated 13 of 47 queries. It removed four superseded traffic-law judgments, grouped three pairs of equivalent provisions under canonical IDs with aliases, and added independently readable provisions that address the question or provide direct supporting evidence. It also removed the private-audio label from the public-photography query. The reviewed set contains 147 canonical judgments and four alias references across the same 47 queries.

The notebook evaluator reproduced the original scores and then rescored the original candidate lists and final rankings with the reviewed labels.

| Metric | Original dense | Original reranked | Reviewed dense | Reviewed reranked |
| --- | ---: | ---: | ---: | ---: |
| Candidate Recall@20 | 66.58% | 66.58% | 69.04% | 69.04% |
| Recall@5 | 55.99% | 51.48% | 52.58% | 53.76% |
| nDCG@5 | 0.5261 | 0.4849 | 0.5187 | 0.5056 |

After review, reranking retrieves about 1.18 percentage points more judged provisions in the top five than the dense order, while placing the higher-graded provisions lower overall. These are rescored results from the same run used to review the labels. A fresh run or separate reviewed queries are needed to establish how well the result generalizes.

The catalog dropped from 405 to 393 rows. Every row had a nonempty OCR file. The removals concerned source scope:

- Historical constitutions previously carried with `unknown` status: `7803`, `7805`, `7809`, `7812`, `7819`.
- Commentary, research, teaching material, reference books, or templates: `10877`, `12351`, `14765`, `15487`, `4467`, `5065`, `9845`.

Laws missing from the prepared corpus despite having OCR were kept for parser review. The existing prepared corpus and Chroma collection still contain articles from four of the removed historical documents. Catalog removals take effect in dense search after regenerating the corpus and index with notebooks 01 and 03.

## Candidate retrieval and reranking experiment

The experiment ran all 47 reviewed queries with BGE-M3 and BGE Reranker v2 M3. It reused the saved Chroma vectors and applied the updated CSV as an allowlist in memory, while keeping core codes and filtering superseded documents. The BM25 trial used an SQLite FTS5 index over the same 19,587 eligible articles, with Khmer word segmentation and article title, number, and text. The active index was not rebuilt.

The 20-article pool used the first 20 of the same dense top 50. Both pools were compared using dense similarity order, cross-encoder order, and equal-weight reciprocal rank fusion (RRF) of those two orders with constant 60. The hybrid candidate trial fused the dense and BM25 top-50 lists with the same RRF settings, then took the first 20 or 50. Dense order here uses the similarity scores before the application's optional recency tie-breaker.

### Candidate retrieval

| Method | Recall@20 | Recall@50 | Queries with zero hits at 20 / 50 |
| --- | ---: | ---: | ---: |
| Dense | **69.04%** | **75.24%** | 8 / 6 |
| BM25 | 30.37% | 45.23% | 22 / 16 |
| Dense + BM25 RRF | 66.26% | 72.42% | 9 / 7 |

The larger dense pool improved candidate recall for 10 queries. The tested BM25 fusion lowered mean candidate recall at both cutoffs. Civil Code Article 900 for the guarantor question was absent from all three top-50 pools.

### Final ranking

| Method | Precision@3 | Recall@3 | nDCG@3 | Precision@5 | Recall@5 | nDCG@5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dense similarity | **43.97%** | **45.79%** | 0.5132 | 32.77% | 52.58% | 0.5228 |
| Rerank 20 | 36.17% | 40.00% | 0.4530 | 32.34% | 53.76% | 0.5059 |
| Rerank 50 | 32.62% | 35.83% | 0.4237 | 28.94% | 51.19% | 0.4767 |
| Dense + reranker RRF on 20 | 41.13% | 41.59% | **0.5304** | **34.47%** | 53.36% | **0.5595** |
| Dense + reranker RRF on 50 | 41.84% | 42.65% | 0.5276 | **34.47%** | **53.89%** | 0.5521 |

For the self-defense query, dense similarity and both fused variants placed Criminal Code Article 33 at rank 2. The reranker alone placed it at rank 6 with 20 candidates and rank 9 with 50 candidates. For the employer-liability query, Civil Code Article 747 reached the candidate pool under every dense configuration but remained outside the final five.

For a five-result output, the 20-candidate fusion had the highest nDCG@5. The 50-candidate fusion had the highest Recall@5, by 0.53 percentage points over the 20-candidate fusion. Treat these as benchmark results for the reviewed set. Production search defaults have not been changed. The per-query output is in `data/dense_retrieval/candidate_ranking_experiment.json`.
