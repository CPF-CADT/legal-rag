# LegalRAG Ground-Truth Benchmark — QA Audit Report (v2.0 Cleaned Draft)

> **Benchmark Status:** `PROVISIONAL` (`ai_draft_pending_human_lawyer_approval`)  
> **Snapshot Date:** `2026-12-18`  
> **Repository / Commit:** `https://github.com/CPF-CADT/legal-rag` (`choun_rathanak` @ `7e1ef31dcd192a653d1faa162f3a6472a2b3a549`)  
> **Canonical Corpus:** `data/dense_retrieval/articles.jsonl` (`55` docs, `5,111` articles, SHA-256 `75052507cc2609c33aabf7583c833ef3d6e07c36375ab1b39771f378af15c533`)  
> **Prior Independent Legal Review Preserved Untouched:** [evaluation/legal_review/LEGAL_REVIEW_REPORT.md](file:///c:/Users/NAKSUU/legal-rag/evaluation/legal_review/LEGAL_REVIEW_REPORT.md)

---

## 1. Deliverable Inventory

All 9 expected benchmark deliverables are now present in `evaluation/ground_truth/`:

| File | Records / Size | Purpose |
| :--- | :---: | :--- |
| [corpus_manifest.json](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/corpus_manifest.json) | 55 docs / 5,111 articles | Exact canonical corpus snapshot, SHA-256, and retriever ID-mapping specification |
| [source_registry.csv](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/source_registry.csv) | 28 sources | Primary/secondary authority classification, PDF SHA-256 hashes, amendment & OCR defect notes |
| [questions.jsonl](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/questions.jsonl) | 58 active queries | Cleaned Khmer queries, 5-class `answerability`, deterministic `dev`/`test` splits, `topic_cluster`, defect flags |
| [qrels.jsonl](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/qrels.jsonl) | 780 judgments | Standardized `0`/`1`/`2` graded qrels with explicit Grade-0 hard negatives and zero repealed positive hits |
| [answer_gold.jsonl](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/answer_gold.jsonl) | 58 answers / 172 claims | Verbatim-grounded Khmer gold answers, atomic claims, mandatory qualifications, forbidden hallucinations |
| [adjudication_log.csv](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/adjudication_log.csv) | 61 audit rows | Full audit trail covering all 58 active cases + 3 explicitly excluded v1.0 queries |
| [evaluation_protocol.md](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/evaluation_protocol.md) | Protocol v2.0 | Corpus rules, relevance scale, split discipline, metrics, and human-lawyer governance gate |
| [validate_ground_truth.py](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/validate_ground_truth.py) | Automated checker | Reproducible SHA-256, schema, referential, split-leakage, repealed-law, and verbatim-quote validator |
| [QA_AUDIT_REPORT.md](file:///c:/Users/NAKSUU/legal-rag/evaluation/ground_truth/QA_AUDIT_REPORT.md) | This report | Cleaning deltas, validator output, corpus remediation backlog, and human lawyer sign-off queue |

---

## 2. Cleaning Deltas: v1.0 Raw Submission → v2.0 Cleaned Benchmark

| Dimension | v1.0 Raw (`data/judgement/judgments.jsonl`) | v2.0 Cleaned (`evaluation/ground_truth/`) | Remediation Applied |
| :--- | :---: | :---: | :--- |
| **Total Queries** | 58 (unlabelled, 3 duplicates/advice) | **58 active** (55 cleaned + 3 `ambiguous`) + 3 logged `EXCLUDED` | Excluded `7453744498967858439` (exact dup of Q#31), `7383494457288609042` & `7383282983567904007` (non-statutory TikTok checklist dups); added `GT_AMB_001`–`003`. |
| **Answerability Labels** | 0 labelled (all assumed answerable) | **5 classes:** `39` answerable, `10` insufficient_evidence, `4` not_in_corpus, `3` ambiguous, `2` historical_only | Explicitly distinguishes corpus absence, insufficient/corrupted text, superseded 1997 Labour texts, and ambiguous queries. |
| **Deterministic Splits** | None (single flat file, near-dups mixed) | **`dev` = 27 (`46.6%`) / `test` = 31 (`53.4%`)**, `0` cluster overlap | Topic-clustered splits keep all near-duplicate clusters (`parking_deposit_liability`, `flagrante_thief_assault`, `divorce_remarriage_bigamy`, `pledge_forfeiture`, `theft_criminal_penalties`, `privacy_unauthorized_recording`, `traffic_accident_civil_liability`, `labour_superseded_indemnity`, `labour_employer_violations_notice`) strictly inside one split. |
| **Qrels Scale & Count** | 683 rows (`1`/`2`/`3` only; `0` negatives) | **780 rows** (`2`: 212, `1`: 403, `0`: **165**) | Standardized to `0`/`1`/`2`; added missing essential/supporting articles (`core-Civil Code-403` on Q#07, `core-Criminal Code-350` on Q#17, `1-article-9` on Q#12, `core-Civil Code-757` on Q#53); upgraded under-rated essentials (`core-Civil Code-403` on Q#49, `core-Criminal Code-357` on Q#34). |
| **Repealed-Law Positive Qrels** | 13 rows from repealed 2007 Road Traffic Law (`4044`) rated `1`–`3` | **0** positive rows from repealed docs (`4044`, `1553`, `1055`) | All repealed & superseded provisions demoted to explicit Grade `0` hard negatives (`validate_ground_truth.py` hard-enforces `0`). |
| **`not_in_corpus` Positive Qrels** | 9 wrong/tangential positive rows across 3 out-of-corpus queries | **0** positive rows across all 4 `not_in_corpus` queries | Every `not_in_corpus` query carries only explicit Grade-0 negatives and `claims: []` abstention gold answers. |
| **Gold Answers & Claims** | **0** (`answer_gold.jsonl` missing in v1.0) | **58 gold answers / 172 verbatim-verified claims** | Every `exact_quote_km` verified character-for-character against `data/dense_retrieval/articles.jsonl`; includes `mandatory_qualifications_km` and `forbidden_hallucinations`. |
| **Source Registry Accuracy** | Overclaimed `verified_by_primary_source` on 25/28 rows | Honest authority & verification statuses on 28/28 rows | Accurately distinguishes secondary mirrors (`khmerlawcode.com`), Royal Palace/Gazette scans, UN/NGO booklets (`5196`, `5198`), and 11 NCDD URLs unavailable on 2026-12-18 re-check. |

---

## 3. Automated Validation Results

Executed via `.venv\Scripts\python.exe evaluation\ground_truth\validate_ground_truth.py` on `2026-12-18`:

```text
========================================================================
LegalRAG Ground-Truth Benchmark Validator (v2.0)
========================================================================
Canonical corpus   : data/dense_retrieval/articles.jsonl
Corpus SHA-256     : 75052507cc2609c33aabf7583c833ef3d6e07c36375ab1b39771f378af15c533 [MATCH]
Canonical articles : 5111
Source records     : 28
Active questions   : 58 (dev=27, test=31)
Excluded logged    : 3
Answerability dist : {'insufficient_evidence': 10, 'not_in_corpus': 4, 'answerable': 39, 'historical_only': 2, 'ambiguous': 3}
Topic clusters     : dev=24, test=21, overlap=0
Total qrels        : 780 {2: 212, 1: 403, 0: 165}
Gold answers       : 58 (total verbatim-verified claims: 172)
Human lawyer queue : 24/58 active cases
Errors             : 0
Warnings           : 0
========================================================================
[PASS] All structural, checksum, referential, split-leakage, repealed-law, and verbatim-quotation checks passed.
[NOTE] Benchmark status remains 'ai_draft_pending_human_lawyer_approval' until certified by a qualified Cambodian lawyer.
```

---

## 4. Open Engineering / Corpus Defects (Tracked, Not Silently Hidden)

This cleaned benchmark accurately evaluates LegalRAG **against the exact current corpus snapshot** (`data/dense_retrieval/articles.jsonl`), while transparently flagging underlying corpus defects that require separate data-pipeline remediation:

1. **Repealed Statutes Still Indexed in Corpus:** `doc 4044` (2007 Road Traffic Law), `doc 1553` (1991 Road Traffic Law), and `doc 1055` (2002 Social Security Law) remain live in `data/dense_retrieval/articles.jsonl` and `tfidf.sqlite3`. They are explicitly scored Grade `0` in `qrels.jsonl` so retrieval contamination is measured rather than rewarded.
2. **Severe OCR / Parsing Truncations in Active Statutes:**
   - `doc 1231` (1997 Labour Law): Arts. 162, 166, 167 truncated mid-sentence; Art. 167 OCR-inverted (`មាន` → `គ្មាន`); Art. 26 7-day serious-misconduct deadline garbled to `ប្រាំប្រាំមួយថ្ងៃ`; Art. 73 FDC >1y notice period (`1231-article-74`) OCR-garbled (`ដប់ប្រាំថ្ងៃ` → `ប្រាំពីរថ្ងៃ`); 343/396 records have shifted `article_number`.
   - `doc 148` (2015 Road Traffic Law): Royal Palace stamp on PDF p.45 dropped true Art. 76 completely and shifted `article_number` by `-1` from Art. 77–89; OCR garbles in Arts. 72, 73, 75, 78.
   - `doc 1` (2017 Road Traffic Amendment): Hallucinates imprisonment in Art. 75 New para 1 and halves minimum fine `800,000` → `400,000` KHR in Arts. 75 New / 77 New / 82 New.
   - `doc 11919` (2018 Labour Law Seniority Indemnity Amendment): Lost all 8 amended articles during ingestion (only 1 cover fragment remains).
   - `doc 17319` (2019 Social Security Law): Missing 41 of 107 articles (including Art. 106 repealing 2002 Law `1055`).
3. **Unapplied 2011 Civil Code Amendments:** 40 Civil Code articles amended by Art. 81 of the 2011 Implementation Law (`NS/RKM/0511/007`) exist in `data/legal_codes/source/amendment.json` but remain unmerged in `core-Civil Code` (affecting cited Arts. 138, 349, 578, 605, 748, 764, 903, 942, 1261).
4. **Evaluator / Web ID-Mapping Bugs:** `experiments/evaluation/bm25_evaluate.py` (`f"{document_id}-{article_number}"`) and `DenseRetriever.get_article(document_id, article_number)` fail on NCDD `{doc}-article-{seq}` IDs and 229 `(document_id, article_number)` collisions.

---

## 5. Human Cambodian Lawyer Sign-Off Queue (24/58 Active Cases)

The following **24 active cases** (`24/58`, `41.4%`) carry `human_lawyer_review_required = true` and MUST be reviewed and signed off by a qualified Cambodian lawyer before this benchmark can be upgraded from `PROVISIONAL` (`ai_draft_pending_human_lawyer_approval`) to `HUMAN_APPROVED`:

| `query_id` | Split | `answerability` | Primary Reason Requiring Qualified Cambodian Lawyer Review |
| :--- | :---: | :--- | :--- |
| `7572833218043399442` | `dev` | `insufficient_evidence` | Truncated/OCR-inverted 1997 Labour Law Arts. 166–167 in corpus |
| `7627723925627079957` | `dev` | `insufficient_evidence` | Absent MLVT holiday-pay Prakas & 2021 Art. 162 amendment; `SRC013` unavailable on re-check |
| `7494908168728890631` | `dev` | `insufficient_evidence` | Absent 2022 Food Safety Law & 2019 Consumer Protection Law |
| `7463740083384896776` | `dev` | `not_in_corpus` | Confirm non-applicability of Criminal Code explosive statutes to CNY gambling/firecrackers |
| `7425139757446892808` | `dev` | `answerable` | Doctrinal scope of Civil Code Art. 735 remuneration vs Art. 734 emergency medical expenses |
| `7391018183219498258` | `dev` | `insufficient_evidence` | Missing true Art. 76 (dropped by Royal Palace stamp) & absent Traffic Fines Sub-Decree |
| `7388774750887120144` | `dev` | `answerable` | Truth vs malice (`អសុទ្ធចិត្ត`) boundary under Criminal Code Art. 305 for online debt shaming |
| `7381023239994215688` | `dev` | `insufficient_evidence` | OCR-corrupted Art. 26 serious-misconduct deadline & ID-card retention scope under Art. 44 |
| `GT_AMB_003` | `dev` | `ambiguous` | OCR-corrupted Art. 73 FDC >1y notice period (`1231-article-74`) |
| `7632879956258721045` | `test` | `answerable` | Judicial interpretation boundary for public-space photography under Civil Code Art. 10 |
| `7609185981979315477` | `test` | `historical_only` | Superseded 1997 Labour Law dismissal indemnity (2018 `11919` lost; 2021 Art. 300 absent) |
| `7584080373156646165` | `test` | `answerable` | Post-2015 temporal gap (2025 Constitution Art. 33 & Nationality Law amendments absent) |
| `7557248250164694280` | `test` | `insufficient_evidence` | Absent MoI/NSSF sub-decrees on pawning National ID, NSSF card, and Residence Book |
| `7566520386666417415` | `test` | `answerable` | 2006 Law on Monogamy absent from corpus (confirm sufficiency of Civil Code + CC 350) |
| `7536416114830527751` | `test` | `insufficient_evidence` | No express consumer boycott statute; interpretive boundary with CC Arts. 265 & 496 |
| `7533858490125733127` | `test` | `answerable` | International IHL treaties (Geneva Conventions/CCM/CWC) absent from domestic corpus |
| `7489681575764888840` | `test` | `insufficient_evidence` | Absent 2007 Education Law & MoEYS discipline rules; doc 5196 is UN booklet |
| `7487117167909981448` | `test` | `answerable` | Absent SSCA/MoI drone flight regulations |
| `7455897294106332423` | `test` | `answerable` | Legality of one-party participant audio/phone recording under Criminal Code Arts. 301/318 |
| `7448128217661164807` | `test` | `answerable` | Scope of Criminal Code Art. 355 family theft immunity when violence occurs (Art. 357) |
| `7420704941645384978` | `test` | `historical_only` | Superseded 1997 Labour Law severance/forum + truncated `17319` (`SRC017` PDF HTTP 500) |
| `7417036552632552712` | `test` | `answerable` | Unregistered marriage separation/property practice + absent 2006 Law on Monogamy |
| `7398798357054950663` | `test` | `insufficient_evidence` | Absent NSSF voluntary healthcare Sub-Decree + truncated `17319` (`SRC017` PDF HTTP 500) |
| `7393974747123436807` | `test` | `insufficient_evidence` | Absent MoJ/NBC 18% interest-cap Prakas + unapplied 2011 amendment on Civil Code Art. 578 |

*(Additionally, all 5 Core Codes (`SRC001`–`SRC005`) were verified only against secondary mirrors on `khmerlawcode.com`, and 11/28 NCDD `/detail/<id>/download` URLs timed out or returned HTTP 500 on 2026-12-18; final certification should confirm current consolidated Royal Gazette status for those instruments.)*
