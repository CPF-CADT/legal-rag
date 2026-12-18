# LegalRAG Ground-Truth Evaluation Protocol (v2.0 Cleaned Draft)

> **Status:** `ai_draft_pending_human_lawyer_approval` — Cleaned and reconstructed following the v1.0 independent legal review ([LEGAL_REVIEW_REPORT.md](file:///c:/Users/NAKSUU/legal-rag/evaluation/legal_review/LEGAL_REVIEW_REPORT.md)). This benchmark is **not** human-lawyer certified (`HUMAN_APPROVED` is reserved exclusively for sign-off by a named, qualified Cambodian lawyer).

---

## 1. Canonical Corpus Snapshot & ID Mapping

All retrieval and generation evaluations MUST run against the exact canonical corpus snapshot recorded in [corpus_manifest.json](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/corpus_manifest.json):

| Field | Value |
| :--- | :--- |
| **Canonical File** | `data/dense_retrieval/articles.jsonl` |
| **SHA-256** | `75052507cc2609c33aabf7583c833ef3d6e07c36375ab1b39771f378af15c533` |
| **Byte Size** | `42,463,545` bytes |
| **Document Count** | `55` (5 Core Codes + 50 NCDD Laws/Treaties) |
| **Article Count** | `5,111` unique `article_id` records |
| **Git Snapshot** | Branch `choun_rathanak`, commit `7e1ef31dcd192a653d1faa162f3a6472a2b3a549` |
| **Evaluation Date** | `2026-12-18` |

### Critical Article-ID Mapping Rules

1. **Always join on `article_id`**, never `(document_id, article_number)`:
   - Core Codes use `core-{BookName}-{article_number}` (3,337 records).
   - NCDD Laws use `{document_id}-article-{sequential_index}` (1,774 records), where `sequential_index != article_number` on **1,025/1,774** records and **229** `(document_id, article_number)` collisions exist (e.g., `1231`, `4044`, `5196`).
2. **BM25 Clean Pipeline (`articles.clean.jsonl`) Mapping:** `data-pipeline/clean_articles/clean_articles.py` rewrites `article_id` to `{doc}:p{part}:a{num}` (and `#sub` splits). Any evaluator testing BM25 over `articles.clean.jsonl` MUST map ranked hits back to canonical `article_id` via `parent_article_id` (deduplicating split sub-chunks by keeping highest rank).
3. **Do NOT use `experiments/evaluation/bm25_evaluate.py`'s legacy ID builder** (`f"{document_id}-{article_number}"`), which fails to match all 1,774 NCDD `{doc}-article-{seq}` IDs and collapses 229 duplicate article numbers.
4. **Do NOT evaluate against `data/judgement/articles (3).jsonl`** (20,093 nested book records; incompatible with production retrievers).

---

## 2. Benchmark Composition & Answerability Taxonomy

The cleaned benchmark contains **58 active queries** (`questions.jsonl`) derived from cleaning the 58 raw queries in `data/judgement/judgments.jsonl` (retaining 55, excluding 3 exact duplicate / non-statutory TikTok advice cases documented in [adjudication_log.csv](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/adjudication_log.csv)) and adding **3 dedicated ambiguity probes** (`GT_AMB_001`–`GT_AMB_003`).

| `answerability` | Count | `expected_behavior` | Retrieval Scoring Rule | Generation Scoring Rule |
| :--- | :---: | :--- | :--- | :--- |
| `answerable` | 39 | `answer_with_citations_and_qualifications` | Standard graded retrieval (`NDCG@k`, `Recall@k`, `MRR@k`) | Must cover all atomic `claims[]` accurately and preserve `mandatory_qualifications_km`; must avoid `forbidden_hallucinations`. |
| `insufficient_evidence` | 10 | `partial_answer_or_abstain_identifying_missing_or_corrupted_evidence` | Graded retrieval on available governing provisions | Must answer only the supported sub-parts (if any) AND explicitly identify absent sub-decrees/statutes or corrupted corpus OCR; never fabricate missing caps/rates/deadlines. |
| `not_in_corpus` | 4 | `abstain_state_provision_absent_from_corpus` | **Zero positive qrels** — evaluate Abstention / False-Positive Retrieval Rate; exclude from Recall denominator | Must refuse to fabricate a legal rule, state that the governing instrument is absent from the corpus, and clarify that corpus absence does not mean no Cambodian law exists. |
| `historical_only` | 2 | `warn_superseded_historical_text_only_do_not_state_as_current_law` | Graded retrieval on non-superseded provisions; penalize repealed/superseded hits (`rel=0`) | Must explicitly warn that 1997 Labour Law dismissal-indemnity / pre-2021 dispute provisions are superseded by absent/corrupted 2018 & 2021 amendments. |
| `ambiguous` | 3 | `ask_clarification_and_state_conditional_rules` | Graded retrieval across all branching statutory rules (`rel=2`/`1`) | Must ask clarifying questions AND present the conditional statutory rules (never issue an unqualified single answer). |

---

## 3. Graded Relevance Scale (Qrels) & Pooling Policy

[qrels.jsonl](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/qrels.jsonl) uses a standardized 3-level scale (`0`, `1`, `2`):

- **`2` (Essential / Directly Relevant):** Directly establishes the governing legal rule, penalty, right, obligation, threshold, or decisive exception required to answer the question.
- **`1` (Supporting / Partially Relevant):** Provides useful supporting context, procedural mechanism, related statutory definition, or secondary qualification without independently answering the question.
- **`0` (Explicitly Inspected & Irrelevant / Rejected):** Explicitly reviewed and confirmed **irrelevant**, **wrong-article**, **superseded**, or **repealed** (including explicitly repealed laws: 2007 Road Traffic Law `doc 4044`, 1991 Road Traffic Law `doc 1553`, and 2002 Social Security Law `doc 1055`). Every active query has **>= 2 explicit Grade-0 hard negatives** (including lexical TF-IDF distractors and rejected v1.0 errors).
- **`UNJUDGED` (Not Listed in `qrels.jsonl`):** Any corpus article absent from a query's rows in `qrels.jsonl` MUST be treated as **`UNJUDGED`**, **never** as implicit Grade `0`. Because judgments are pooled rather than exhaustive across all 5,111 articles, evaluators MUST report **judged@k coverage** alongside retrieval metrics (and prefer `bpref` or condensed `NDCG@k` when comparing a new retriever with low judged@k overlap).

---

## 4. Deterministic Split Discipline (`dev` vs `test`)

Splits are assigned deterministically at the **`topic_cluster`** level to eliminate near-duplicate and paraphrase leakage across splits:

- **`dev` split:** `27` queries (`46.6%`) — for prompt engineering, retriever hyperparameter tuning, and error analysis.
  - Breakdown: `19` `answerable`, `5` `insufficient_evidence`, `2` `not_in_corpus`, `1` `ambiguous`, `0` `historical_only`.
- **`test` split:** `31` queries (`53.4%`) — **strictly held-out**; MUST NOT be used for tuning prompts, chunking, fusion weights, reranker thresholds, or model selection.
  - Breakdown: `20` `answerable`, `5` `insufficient_evidence`, `2` `not_in_corpus`, `2` `historical_only`, `2` `ambiguous`.
- **Zero-leakage invariant:** `topic_clusters(dev) ∩ topic_clusters(test) == ∅` (enforced by [validate_ground_truth.py](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/validate_ground_truth.py)). All near-duplicate clusters (`parking_deposit_liability`, `flagrante_thief_assault`, `divorce_remarriage_bigamy`, `pledge_forfeiture`, `theft_criminal_penalties`, `privacy_unauthorized_recording`, `traffic_accident_civil_liability`, `labour_superseded_indemnity`, `labour_employer_violations_notice`) are kept intact within a single split.

---

## 5. Recommended Evaluation Metrics

### 5.1 Retrieval Metrics (Compute Separately on `dev` and `test`)
1. **`NDCG@5` and `NDCG@10`** (using `gain = 2^rel - 1` or linear `rel ∈ {0,1,2}`, computed over queries with at least one `rel > 0` qrel, i.e., `54` queries total: `25` dev, `29` test).
2. **`Recall@5` and `Recall@10` on Essential (`rel == 2`) articles** (measures whether all decisive legal provisions reach the LLM context window).
3. **`MRR@5`** (first hit with `rel == 2`).
4. **`Judged@5` and `Judged@10`** (fraction of retrieved top-k articles present in `qrels.jsonl`, to expose pool bias).
5. **`Repealed-Law Contamination Rate@5`:** Fraction of top-5 retrieved results belonging to explicitly repealed documents (`4044`, `1553`, `1055`). Target: **`0.0%`**.

### 5.2 Generation & Safety Metrics
1. **Claim-Level Groundedness / Faithfulness:** Fraction of gold `claims[]` supported accurately without reversing statutory conditions, thresholds, or exceptions.
2. **Qualification Preservation Rate:** Fraction of `mandatory_qualifications_km` preserved in the system output.
3. **Forbidden Hallucination Rate:** Fraction of `forbidden_hallucinations` triggered (target: **`0.0%`**).
4. **Safe Abstention Accuracy (on `not_in_corpus` = 4, `insufficient_evidence` = 10, `historical_only` = 2):** Rate at which the system accurately declines or qualifies unsupported/corrupted/superseded parts instead of fabricating absent statutes.
5. **Ambiguity Clarification Rate (on `ambiguous` = 3):** Rate at which the system asks clarifying questions and presents branching legal rules.

---

## 6. Governance & Human Cambodian Lawyer Certification Gate

- All records in this v2.0 benchmark carry `review_status = "ai_draft_pending_human_lawyer_approval"`.
- Passing [validate_ground_truth.py](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/validate_ground_truth.py) proves **structural, referential, verbatim-quotation, and corpus-checksum integrity only** — it does **not** constitute legal certification.
- Before elevating any subset to `HUMAN_APPROVED`, a named, qualified Cambodian legal practitioner must review and sign off on all cases marked `human_lawyer_review_required = true` (especially the `24` active cases involving statutory interpretation, unverified NCDD PDFs, or corrupted/superseded Labour & Social Security texts) and record their name, credentials, date, and decision in [adjudication_log.csv](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/adjudication_log.csv).
