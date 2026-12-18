# LegalRAG — Independent Legal Review & Ground-Truth Adjudication Report

> **Independent Reviewer Notice & Non-Legal-Advice Disclaimer:** This report was prepared by an independent AI legal reviewer applying statutory-interpretation and evidential-verification standards for Cambodian law. It does **not** represent review by a licensed Cambodian attorney, an official judicial or legislative authority, or formal legal advice. All items flagged `human_lawyer_review_required = true` (23/58 cases; 65/683 qrels) and any final benchmark certification require review and sign-off by a qualified Cambodian lawyer.

---

## 1. Overall Verdict and Benchmark Readiness Status

- **Overall Benchmark Status:** **`REJECTED`**
- **Safe to Use for Measuring LegalRAG Retrieval or Answer Quality?** **NO.**

The submitted benchmark artifacts across `evaluation/ground_truth/` and `data/judgement/` are **incomplete and contain critical legal, textual, and provenance defects** that would actively reward LegalRAG for retrieving **repealed statutes**, **superseded pre-amendment text**, **OCR-inverted/truncated articles**, and **wrong statutory provisions**, while providing **zero gold answers** for evaluating generation quality:

1. **Incomplete First-Stage Deliverables (7 of 9 Missing):** `evaluation/ground_truth/` contains only `corpus_manifest.json` and `source_registry.csv`. All seven benchmark task and QA deliverables (`questions.jsonl`, `qrels.jsonl`, `answer_gold.jsonl`, `adjudication_log.csv`, `evaluation_protocol.md`, `validate_ground_truth.py`, and `QA_AUDIT_REPORT.md`) are **missing**.
2. **Critical Legal Errors in `data/judgement/judgments.jsonl`:**
   - **13 qrel rows (including two Grade-3 "highest relevance" labels)** cite the **2007 Law on Road Traffic (`4044`, `NS/RKM/0207/007`)**, which was **explicitly repealed in full** by Article 92 of the 2015 Law on Road Traffic (`148`, `NS/RKM/0115/001`, verified visually on Royal Palace scan PDF p.51).
   - **Superseded pre-amendment articles** are rated Grade 2–3 as current law across the 1997 Labour Law (`1231` Arts. 89, 90, 91, 94 replaced by 2018 Seniority Indemnity Law `NS/RKM/0618/010`, whose corpus file `11919` lost 100% of its 8 amended articles; Art. 139 replaced by 2007 Law `694`; Arts. 162 & 300 amended by 2021 Law `NS/RKM/1021/011`, absent from corpus) and the 2015 Road Traffic Law (`148` Arts. 47, 48, 75, 77, 82 replaced by 2017 Law `NS/RKM/0117/002`).
   - **Critical OCR & Article-Drop Failures in Cited Records:** Visually verified against Royal Palace scans — the Royal Palace stamp on `SRC006` PDF p.45 obscured the heading of **Article 76 (refusing to stop for traffic police)**, causing OCR to drop Article 76 entirely and shift `corpus_article_number` by `-1` from true Art. 77 through Art. 89; `judgments.jsonl` Q#52 (`7391018183219498258`) then mislabeled **`148-article-74` (true Art. 75, driving without a license)** as Grade 3! Meanwhile, 1997 Labour Law Arts. 162 (`1231-article-163`), 166 (`1231-article-167`), and 167 (`1231-article-168`) are truncated mid-sentence at PDF page headers, Art. 167 has a meaning-inverting OCR error (`មាន` → `គ្មាន`), and Art. 26 garbles the statutory 7-day dismissal deadline (`ប្រាំពីរថ្ងៃ` → `ប្រាំប្រាំមួយថ្ងៃ`).
   - **Un-applied 2011 Civil Code Amendments:** 9 Civil Code articles cited in `judgments.jsonl` (`138, 349, 578, 605, 748, 764, 903, 942, 1261`) retain un-amended 2007 text despite Article 81 of the 2011 Implementation Law (`NS/RKM/0511/007`) existing locally in `data/legal_codes/source/amendment.json`.
   - **Out-of-Corpus Questions Treated as Answerable with Wrong Statutes:** Gambling/CNY firecrackers (Q#28) cites weapons/military-explosives felonies (Criminal Code Arts. 488, 490); NADR/អ.ដ.ក. (Q#47) cites general court execution/prescription articles; Commercial Arbitration (Q#02) cites provisional-disposition deadlines; Self-employed NSSF healthcare (Q#50) cites public-sector-only `17319-article-48`; Maximum legal interest rate (Q#51) asks for a numeric cap (18% Prakas) absent from the corpus.
3. **Zero Gold Answers (`0` claims) & Severe Retrieval-Methodology Defects:** No `answer_gold.jsonl` exists; no relevance-scale rubric (`evaluation_protocol.md`) exists; `judgments.jsonl` uses an undocumented 1–3 scale with **zero Grade-0 (irrelevant)** labels; contains **two exact duplicate query pairs** (Q#31/Q#32 and Q#55/Q#56) and three near-duplicate pairs; and derives all 58 queries from `@haylawtalk` TikTok videos.

---

## 2. Exact Repository Commit and Corpus Snapshots Reviewed

- **Repository:** `https://github.com/CPF-CADT/legal-rag`
- **Checked-Out Branch:** `choun_rathanak`
- **Exact Commit SHA:** `7e1ef31dcd192a653d1faa162f3a6472a2b3a549`
- **Working Tree State:** **DIRTY** (`data/articles.jsonl` deleted in working tree; unstaged edits in `data-pipeline/TF-IDF/*`, `data-pipeline/bm25/build_bm25_index.ipynb`, `experiments/evaluation/bm25_evaluate.py`; untracked `evaluation/` and `data-pipeline/TF-IDF/compat.py`).
- **Independent Verification Date:** `2026-12-18` (UTC)

### Corpus Snapshot Comparison (Independently Re-Hashed & Verified)

| Snapshot | Path | Size (bytes) | SHA-256 (Verified) | Docs | Articles | Overlap with `judgments.jsonl` (464 unique IDs) | Active App / Mismatch Status |
|---|---|---:|---|---:|---:|---:|---|
| **Canonical Active Corpus** | `data/dense_retrieval/articles.jsonl` | 42,463,545 | `75052507cc2609c33aabf7583c833ef3d6e07c36375ab1b39771f378af15c533` | 55 | 5,111 | **464 / 464 (100%)** | Configured in `legalrag/retrieval/config.py` (`RetrievalConfig.article_path`) & synced with `data/dense_retrieval/tfidf.sqlite3` (`articles_sha256` match verified). ChromaDB dir `data/dense_retrieval/chroma_db/` is empty locally. |
| **Judgement Folder Dump** | `data/judgement/articles (3).jsonl` | 29,209,539 | `c8215e76e9eeb5787cce99321fa85703309e28f432f83e2e022d408da1825a36` | 358 books | 20,093 nested (`963` top + `13,464` ch + `5,666` sec) | **460 / 464 (MISSING 4 IDs)** | **MISMATCH:** Different snapshot from active production corpus (`4,392` overlap, `719` canonical-only, `15,701` dump-only). Missing `5196-article-16`, `19`, `28`, `37` cited in `judgments.jsonl`! |
| **Git HEAD / `origin/main`** | `git:HEAD:data/articles.jsonl` (deleted in working tree) | 39,531,853 | `802147f8b5777639f1fbd2b14d45bd454aabc1420fac7ca7cbac1151492f2c93` | 49 | 4,878 | Not active in working tree | **MISMATCH:** Missing 6 documents (`1951, 1962, 1985, 1988, 1989, 6980` = 233 articles) vs canonical corpus; input expected by `clean_articles.py`. |
| **Normalized Preview** | `data/legal_codes/normalized/articles_with_core_codes.preview.jsonl` | 48,430,370 | `48ddd15c48457dd70843207925c0b51f299aa48fbe739bb2b1049e66bcccd7be` | 95 | 6,638 | Superseded preview | Historical preprocessing artifact; not used by production retriever. |

**Key Finding:** All SHA-256 hashes and document/article counts in `evaluation/ground_truth/corpus_manifest.json` were **independently verified and match disk**. However, placing `data/judgement/articles (3).jsonl` inside `data/judgement/` alongside `judgments.jsonl` creates a dangerous corpus-snapshot mismatch because `judgments.jsonl` actually aligns with `data/dense_retrieval/articles.jsonl` (464/464 IDs), NOT `articles (3).jsonl` (missing 4 cited IDs of doc `5196`).

---

## 3. Files Actually Inspected and Missing Deliverables

| Category | Path | Status | Verified SHA-256 / Notes |
|---|---|---|---|
| **First-stage (`evaluation/ground_truth/`)** | `evaluation/ground_truth/corpus_manifest.json` | **PRESENT & INSPECTED** | `6c0c5583ec6d368af89a3e0c6926557351a1324cd0d8d83795ebd374707156e5` (49,584 B) |
| **First-stage (`evaluation/ground_truth/`)** | `evaluation/ground_truth/source_registry.csv` | **PRESENT & INSPECTED** | `822e17cf4f4fd5895b33cbeb339b6ff702e04d77d0d04167cdba1d4dd116ad8d` (32,132 B; 28 source rows) |
| **First-stage (Missing)** | `evaluation/ground_truth/questions.jsonl` | **MISSING** | Not created |
| **First-stage (Missing)** | `evaluation/ground_truth/qrels.jsonl` | **MISSING** | Not created |
| **First-stage (Missing)** | `evaluation/ground_truth/answer_gold.jsonl` | **MISSING** | Not created (`0` gold answers / `0` claims submitted) |
| **First-stage (Missing)** | `evaluation/ground_truth/adjudication_log.csv` | **MISSING** | Not created |
| **First-stage (Missing)** | `evaluation/ground_truth/evaluation_protocol.md` | **MISSING** | Not created |
| **First-stage (Missing)** | `evaluation/ground_truth/validate_ground_truth.py` | **MISSING** | Not created |
| **First-stage (Missing)** | `evaluation/ground_truth/QA_AUDIT_REPORT.md` | **MISSING** | Not created |
| **Submitted Judgement Data (`data/judgement/`)** | `data/judgement/judgments.jsonl` | **PRESENT & INSPECTED (100%)** | `72328617abd5a6096cf01b7fcc1ce418d8d4df04bf5fa761cd67f616e7896cee` (72,907 B; 58 queries, 683 qrels) |
| **Submitted Judgement Data (`data/judgement/`)** | `data/judgement/tiktok_captions.json` | **PRESENT & INSPECTED** | `5593fb810e91abd2c8bac9ff6fd1a7ccd633c2781a6441a906cb532030b2ba97` (556,071 B; 59 entries, 58 unique video IDs; duplicate `7572833218043399442`; 1 `no_subtitle_found` for `7584080373156646165`) |
| **Submitted Judgement Data (`data/judgement/`)** | `data/judgement/articles (3).jsonl` | **PRESENT & INSPECTED** | `c8215e76e9eeb5787cce99321fa85703309e28f432f83e2e022d408da1825a36` (29,209,539 B; 358 books, 20,093 nested articles) |
| **Supporting Repo Files Inspected** | `data/dense_retrieval/articles.jsonl`, `data/dense_retrieval/tfidf.sqlite3`, `data/legal_codes/source/amendment.json`, `data/khmer_legals_source.csv`, `legalrag/retrieval/config.py`, `legalrag/retrieval/dense.py`, `data-pipeline/clean_articles/clean_articles.py`, `experiments/evaluation/bm25_evaluate.py`, `JUDE.md`, `PROMT.md` | **PRESENT & INSPECTED** | Read-only verification only; zero modifications made |

---

## 4. Source Authority and Legal-Text Verification Coverage

- **Total Source Records in `source_registry.csv`:** `28` (`SRC001`–`SRC028`).
- **Sources Actively Cited in `data/judgement/judgments.jsonl`:** `12` (`SRC001–SRC008`, `SRC012`, `SRC013`, `SRC017`, `SRC026`).
- **Independent PDF Download & SHA-256 Verification Coverage (2026-12-18):**
  - **17 / 28 (60.7%)** PDFs were independently downloaded and matched `source_registry.csv`'s `pdf_sha256` byte-for-byte (`10 / 12` cited sources: `SRC001–SRC008`, `SRC012`, `SRC026`; plus 7 uncited sources: `SRC009, SRC018, SRC021–SRC024, SRC027`).
  - **11 / 28 (39.3%)** `library.ncdd.gov.kh/detail/<id>/download` endpoints (`SRC010, SRC011, SRC013, SRC014, SRC015, SRC016, SRC017, SRC019, SRC020, SRC025, SRC028`, including **2 / 12** cited sources: `SRC013` doc `694` and `SRC017` doc `17319`) returned **HTTP 500 Internal Server Error** or **read timeout** during independent re-verification on 2026-12-18. None of these 11 PDFs were rubber-stamped as verified.
- **Visual Primary-Page Inspection (PyMuPDF PNG Rendering):** Performed on key Royal Kram, repeal, and disputed statutory pages of `SRC001` (p.1), `SRC002` (p.2), `SRC003` (p.1), `SRC004` (p.1), `SRC005` (p.1), `SRC006` (p.42, 43, 45, 50, 51), `SRC007` (p.6, 7), `SRC008` (p.8), `SRC012` (p.12, 14, 26, 28, 62, 64, 66, 67), and `SRC026` (p.1).
- **Overclaiming in `source_registry.csv`:** Every single one of the 28 rows in `source_registry.csv` was labeled `verified_by_primary_source` by the first-stage agent — even secondary mirrors (`khmerlawcode.com` for `SRC001–SRC005`), an OHCHR/UNICEF Cambodia booklet (`SRC026`), an NGO (JRS) draft translation (`SRC027`), and an informational ILO Khmer translation (`SRC024`). Under Section 2.2 and Section 3 rules, secondary mirrors and non-authentic translations cannot be certified as primary official sources.

---

## 5. Source Records Reviewed and Status Breakdown (`source_review.csv`)

All **28 / 28** source records were reviewed (`evaluation/legal_review/source_review.csv`):

| Source Review Verdict | All 28 Sources (`n / 28`) | Cited in `judgments.jsonl` (`n / 12`) | Source IDs |
|---|---:|---:|---|
| `PASS_PRIMARY_SOURCE_VERIFIED` | 0 | 0 | — |
| `PASS_OFFICIAL_COPY_VERIFIED` | 0 | 0 | — |
| `PARTIAL_SECONDARY_SOURCE_ONLY` | 7 (25.0%) | 5 (41.7%) | Cited: `SRC001, SRC002, SRC003, SRC005, SRC026`; Uncited: `SRC024, SRC027` |
| `TEXT_MISMATCH` | 7 (25.0%) | 5 (41.7%) | Cited: `SRC004, SRC006, SRC007, SRC008, SRC012`; Uncited: `SRC009, SRC014` |
| `SOURCE_UNAVAILABLE` | 10 (35.7%) | 2 (16.7%) | Cited: `SRC013, SRC017`; Uncited: `SRC010, SRC011, SRC015, SRC016, SRC019, SRC020, SRC025, SRC028` |
| `LEGAL_STATUS_UNVERIFIED` | 4 (14.3%) | 0 | Uncited: `SRC018, SRC021, SRC022, SRC023` |
| `FAIL_WRONG_SOURCE` | 0 | 0 | — |

*(Note: `SRC014` [`11919`] both returned HTTP 500 on `/download` and was independently confirmed in the corpus to have lost 100% of all 8 amended articles, leaving only a 3-line cover fragment; it is classified `TEXT_MISMATCH` with the download failure explicitly noted.)*

---

## 6. Questions Reviewed and Legal Verdicts (`case_review.csv`)

All **58 / 58 (100%)** questions in `data/judgement/judgments.jsonl` were reviewed (`evaluation/legal_review/case_review.csv`):

| Per-Case Verdict | Count (`n / 58`) | Share | Explanation |
|---|---:|---:|---|
| `PASS` | **0** | 0.0% | Zero cases qualify for unconditional `PASS` because `answer_gold.jsonl`, `evaluation_protocol.md`, and Grade-0 qrels do not exist, and all Core Code sources are secondary mirrors (`khmerlawcode.com`) without full post-promulgation amendment verification. |
| `PASS_WITH_QUALIFICATION` | **34** | 58.6% | Substantively defensible core-code qrels (or empty qrels for Q#14), but qualified by missing gold answers, missing Grade-0 labels, secondary mirror provenance, un-applied minor 2011 Civil Code edits, near-duplicates, or interpretive scope caveats. |
| `FAIL` | **20** | 34.5% | Established material legal, repealed-law, superseded-amendment, OCR-corruption, wrong-article, missing-essential-article, or out-of-corpus defects. |
| `NEEDS_REVIEW` | **1** | 1.7% | Q#20 (`7536416114830527751`, boycotting Thai products vs racial discrimination/incitement) — requires qualified Cambodian lawyer adjudication on non-codified boycott boundaries. |
| `EXCLUDE` | **3** | 5.2% | Exact duplicate Q#32 (`7453744498967858439`, duplicates Q#31) and non-statutory practical-advice duplicates Q#55 (`7383494457288609042`) & Q#56 (`7383282983567904007`). |

**Severity Breakdown across 58 Cases:** `CRITICAL`: **9** (15.5%) | `HIGH`: **14** (24.1%) | `MEDIUM`: **23** (39.7%) | `LOW`: **12** (20.7%).
**Cases Requiring Qualified Cambodian Lawyer Review:** **23 / 58 (39.7%)**.

---

## 7. Answer Claims Reviewed (`claim_review.csv`)

- **Submitted Gold Answer Claims:** **`0`** (`evaluation/ground_truth/answer_gold.jsonl` does not exist).
- `evaluation/legal_review/claim_review.csv` contains the mandatory 15-column schema header with zero fabricated rows. LegalRAG answer correctness, completeness, and verbatim Khmer quotation fidelity **cannot currently be evaluated** against this benchmark.

---

## 8. Qrel Judgments Reviewed and Verdicts (`qrels_review.csv`)

All **683 / 683 (100%)** submitted `(query_id, article_id, relevance)` rows across 464 unique `article_id`s in `data/judgement/judgments.jsonl` were reviewed (`evaluation/legal_review/qrels_review.csv`):

| Qrel Verdict | Count (`n / 683`) | Share | Breakdown |
|---|---:|---:|---|
| `PASS` | **535** | 78.3% | Valid ID in canonical corpus and topically/legally relevant at submitted grade (under undocumented 1–3 scale; secondary mirror caveat). |
| `NEEDS_REVIEW` | **86** | 12.6% | Truncated/OCR-garbled Labour & Traffic records (16), un-applied 2011 Civil Code amendments (12), unavailable PDFs `694`/`17319` (19), 2021-amended Labour Law Arts. 162/300 (3), and qrels on 3 excluded duplicate/advice queries (36). |
| `WRONG_ARTICLE` | **46** | 6.7% | Explicitly repealed 2007 Road Traffic Law `4044` (13), superseded 2018 Labour Law Arts. 89/90/91/94 (7), superseded 2007 Labour Law Art. 139 (1), superseded 2015 Road Traffic Arts. 47/48/75/77/82 (5), off-topic/wrong statutes in Q#02, Q#19, Q#23, Q#28, Q#39, Q#42, Q#47, Q#50, Q#52, Q#55, Q#56, Q#58 (20). |
| `OVER_RATED` | **14** | 2.0% | Over-rated tangential/secondary articles (Q#02, Q#03, Q#08, Q#09, Q#22, Q#23, Q#40, Q#42). |
| `UNDER_RATED` | **2** | 0.3% | `core-Criminal Code-357` (rel=1 → 3 in Q#34 robbery/violence during theft) and `core-Civil Code-403` (rel=2 → 3 in Q#49 liability-waiver invalidity). |
| `UNJUSTIFIED_ZERO` | **0** | 0.0% | **Zero** Grade-0 judgments exist anywhere in `judgments.jsonl`. |
| `INVALID_ARTICLE_ID` | **0** | 0.0% | All 683 rows resolve to existing IDs in `data/dense_retrieval/articles.jsonl` (though 4 rows for doc `5196` do **not** exist in `data/judgement/articles (3).jsonl`). |

*(Separately, two cases failed specifically for **`MISSING_ESSENTIAL_ARTICLE`**: Q#07 omitted `core-Civil Code-403`, and Q#17 omitted `core-Criminal Code-350`.)*

---

## 9. Unanswerable, Ambiguous, and Out-of-Corpus Cases

`data/judgement/judgments.jsonl` has **no `answerability` field** at all. Independent corpus search verified:

- **Accepted (with qualification) — 1 case:**
  - **Q#14 (`7593662455373434120`, landlord/hotel reporting tenants & foreigners to Sangkat police):** Submitted with `judgments: []`. Accepted as `not_in_corpus` (`PASS_WITH_QUALIFICATION`), because Cambodia's Immigration Law and Residential Security Sub-Decree are absent from the 55-doc corpus, but must be explicitly tagged `not_in_corpus` with an expected abstention answer.
- **Rejected (falsely treated as answerable with qrels) — 3 fully `not_in_corpus` cases + 9 partially out-of-corpus cases:**
  - **Fully `not_in_corpus` (`FAIL`):**
    1. **Q#02 (`7626193051270106389`)** — Commercial Arbitration (2006 Law on Commercial Arbitration absent; 0 hits for `មជ្ឈត្តការ`).
    2. **Q#28 (`7463740083384896776`)** — Gambling/cards & CNY firecrackers (1996 Law on Suppression of Gambling & municipal firecracker directives absent; 0 hits for `ល្បែងស៊ីសង`, `ផាវ`, `កាំជ្រួច`).
    3. **Q#47 (`7406960228756884743`)** — NADR / `អ.ដ.ក.` (Nov 2023 Royal Decree absent; 0 hits).
  - **Partially out-of-corpus / missing governing special statutes or implementing Prakas/Sub-Decrees:**
    - **Q#51 (`7393974747123436807`, `FAIL`)** — Asks maximum legal interest rate (18% MoJ/NBC Prakas absent; 0 hits for `១៨%`/`ប្រកាសអត្រាការប្រាក់`; Civil Code Art. 318 is only the 5% default statutory rate!).
    - **Q#50 (`7398798357054950663`, `FAIL`)** — Self-employed voluntary NSSF healthcare conditions (explicitly delegated to a Sub-Decree by `17319-article-56`, absent from corpus).
    - **Q#52 (`7391018183219498258`, `FAIL`)** — Yellow-light / right-turn-on-red fines (Sub-Decree on Traffic Fines absent from corpus) AND true Art. 76 dropped from corpus!
    - **Q#16 (`7557248250164694280`, `FAIL`)** — Pawning National ID / NSSF card / Residence Book (MoI/Sub-Decree prohibitions absent).
    - **Q#22 (`7494908168728890631`, `FAIL`)** — Expired food sales (2022 Food Safety Law & 2019 Consumer Protection Law absent).
    - **Q#23 (`7489681575764888840`, `FAIL`)** — Teacher cutting student hair (2007 Law on Education & MoEYS directives absent).
    - **Q#17 & Q#44** — 2006 Law on Monogamy absent; **Q#24** — Drone regulations absent; **Q#21** — IHL treaties absent; **Q#45** — Noise Sub-Decree No. 42 absent.

---

## 10. Critical Legal Errors That Could Mislead Users (9 `CRITICAL` Cases)

1. **Repealed 2007 Road Traffic Law (`4044`) Rated Grade 3 as Current Law (Q#12, Q#18, Q#41, Q#52):**
   - **Primary Evidence:** `SRC006` (`148`, 2015 Road Traffic Law `NS/RKM/0115/001`, Royal Palace scan PDF p.51, Art. 92) explicitly states: *"ច្បាប់ស្ដីពីចរាចរណ៍ផ្លូវគោក ដែលត្រូវបានប្រកាសឱ្យប្រើដោយព្រះរាជក្រមលេខ នស/រកម/០២០៧/០០៧ ចុះថ្ងៃទី ០៨ ខែ កុម្ភៈ ឆ្នាំ ២០០៧ ត្រូវទុកជានិរាករណ៍ ហើយត្រូវជំនួសដោយច្បាប់នេះ។"*
   - **User Harm:** `4044-article-84` (rel=3 in Q#12) states 2–5 years prison for fake license plates, whereas current 2015 Law Art. 79 (`148-article-77`) cross-references Criminal Code Art. 629 (5–10 years). `4044-article-82`, `86–89` contain obsolete 2007 fine ranges (25,000–200,000 KHR).
2. **Wrong Article Rated Grade 3 Because Royal Palace Stamp Dropped True Art. 76 (Q#52 `7391018183219498258`):**
   - **Primary Evidence:** `SRC006` PDF p.45 (printed `៤៥/៥១`) shows the circular Royal Palace stamp directly over `មាត្រា ៧៦._` (*"ជនណាបើកបរយានយន្តមិនព្រមបញ្ឈប់យានយន្តតាមការបញ្ជារបស់មន្ត្រីនគរបាលចរាចរណ៍ផ្លូវគោក..."*). Corpus OCR dropped Art. 76 entirely.
   - **User Harm:** `judgments.jsonl` rated **`148-article-74` (true Art. 75, driving without a license)** at **Grade 3** for refusing to stop for police — AND `148-article-74` itself is both **superseded by 2017 Amendment Art. 75 New** and **OCR-corrupted** (hallucinating an exemption for driving instructors/examinees instead of motorcycles/tricycles!).
3. **Superseded 1997 Labour Law Dismissal-Indemnity Regime Rated Grade 3 (Q#11, Q#43):**
   - **Primary Evidence:** `NS/RKM/0618/010` (2018-06-26, doc `11919`) replaced Arts. 87, 89, 90, 91, 94, 110, 120, 122 of the 1997 Labour Law, abolishing dismissal indemnity (`ប្រាក់បំណាច់បណ្តេញចេញ`) for UDCs and establishing semi-annual seniority indemnity (`ប្រាក់បំណាច់អតីតភាពការងារ`, 15 days/year). Corpus `11919` lost 100% of all 8 articles (`11919-article-1` is a 3-line cover fragment). Similarly, 2021 Law `NS/RKM/1021/011` (absent from corpus) amended Arts. 162 and 300 (expanding individual-dispute recourse to the Arbitration Council / Labour Court).
   - **User Harm:** Grading `1231-article-90/91/92` (Arts. 89–91) and `1231-article-301` (Art. 300) at Grade 3 teaches users pre-2018 severance rules and pre-2021 dispute procedures.
4. **Meaning-Inverting & Truncated Annual-Leave / Holiday Statutes Rated Grade 3 (Q#01, Q#08, Q#11, Q#43):**
   - **Primary Evidence:** Visually verified on `SRC012` (`1231`, 1997 Labour Law) PDF pp.64, 66, 67 (printed pp.1876, 1878, 1879):
     - **Art. 166 (`1231-article-167`, rel=3):** Cut off mid-sentence at `ច្បាប់ ស្តីពី ការងារ`, losing all 5 substantive paragraphs (including the `មួយថ្ងៃកន្លះ` 1.5 days/month accrual rate and seniority bonus days).
     - **Art. 167 (`1231-article-168`, rel=3):** OCR inverted `មានគ្រោងឱ្យប្រាក់បំណាច់` ("providing an indemnity in lieu of leave") to **`គ្មានគ្រោងឱ្យប្រាក់បំណាច់`** ("NOT providing" — exact opposite legal rule!) and chopped off paragraph 4 at the page break.
     - **Art. 162 (`1231-article-163`, rel=1):** Cut off after 1 line (`...កម្មករនិយោជិត ច្បាប់ ស្តីពី ការងារ`) AND amended in 2021.
     - **Art. 161 (`1231-article-162`, rel=3):** OCR mangled `ថ្ងៃបុណ្យឈប់សំរាក` (paid public holidays) into `ថ្ងៃឈប់សម្រាកប្រចាំសប្តាហ៍` (weekly rest days) and `ថិរវេលា` into `ថវិកាវេល`.
5. **Felony Weapons/Explosives Statutes Misapplied to CNY Cards & Firecrackers (Q#28 `7463740083384896776`):**
   - Citing Criminal Code Arts. 488 (5–10 years prison for weapons/explosives stockpiling) and 490 (6 months–3 years prison for carrying explosives) at Grade 2 for Chinese New Year playing cards and firecrackers — while the 1996 Gambling Law and municipal firecracker directives are absent — teaches severely distorted criminal penalties.
6. **Imprisonment Hallucination in 2017 Road Traffic Amendment (`1-article-7`, `SRC007`):**
   - Visually verified on `SRC007` PDF p.7 (printed `៧/៨`): Art. 75 New para 1 prescribes an **administrative fine** (`ត្រូវពិន័យអន្តរការណ៍តាមការកំណត់នៃអនុក្រឹត្យ`) for first-time driving without a license, and para 2 sets repeat-offense fines at `៨០០ ០០០`–`៤ ០០០ ០០០` KHR. Corpus `1-article-7` hallucinated **`ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារ`** (imprisonment!) and halved the minimum fine to `៤០០ ០០០` KHR.

---

## 11. Text/OCR, ID Mapping, Amendment, Date, and Source-Link Problems

1. **Systematic OCR Corruption on Cited Records:**
   - `1231-article-26` (Art. 26, `SRC012` PDF p.14): 7-day serious-misconduct dismissal limit (`ប្រាំពីរថ្ងៃ`) garbled to `ប្រាំប្រាំមួយថ្ងៃ`.
   - `1231-article-69` (Art. 68, `SRC012` PDF p.28): `ល័ក្ខខ័ណ្ឌនៃការងារ` garbled to `លក្ខ័ណ្ឌនៃការព្យួរការងារ` ("work suspension").
   - `1231-article-169` (Art. 168, `SRC012` PDF p.67): `ដោយមិនគិតពីបំណាច់សងសោហ៊ុយ` garbled to `ជារបស់អតីតភាព`.
   - `1231-article-363` (true Art. 372, `corpus_num=372`): `ការឈប់សម្រាកប្រចាំឆ្នាំ` garbled to `ការយល់ព្រមប្រចាំឆ្នាំ` / `ការលាកែប្រែ`.
   - `148-article-71` (true Art. 72, `SRC006` PDF p.45): `ក្នុងករណីយានជំនិះរបស់ខ្លួន` garbled to `ក្នុងការឃាត់យានជិះរបស់ខ្លួន`.
   - `148-article-78` (true Art. 80): `៤ ០០០ ០០០ (បួនលាន)` garbled to `៤ ០០០ ០០០(ប្រាំបួនលាន)`.
   - `17319-article-56`: Duplicated phrase `ក្នុងផ្នែកថែទាំសុខភាពតាមរបបភាគទានដោយស្ម័គ្រចិត្ត` twice; doc `17319` missing 41 of 107 articles.
2. **Article ID & Numbering Mismatches (Independently Verified):**
   - In `data/dense_retrieval/articles.jsonl`: **1,025 / 1,774** NCDD records have `sequential_index != article_number`; **229** `(document_id, article_number)` groups collide (`269` extra duplicate rows).
   - `DenseRetriever.get_article(document_id, article_number)` (`legalrag/retrieval/dense.py` L89–99) returns only the first matching record, causing silent web misrouting across all 229 collisions.
   - `experiments/evaluation/bm25_evaluate.py` (L21–24) constructs IDs as `f"{document_id}-{article_number}"`, which breaks matching against `{document_id}-article-{seq}` for all 1,774 NCDD records.
   - `data-pipeline/clean_articles/clean_articles.py` rewrites `article_id` to `{doc}:p{part}:a{num}` and expects `data/articles.jsonl` (4,878 records), incompatible with canonical `article_id`s unless mapped via `parent_article_id`.
3. **False `publication_date = "2024"` Sabotages `DenseRetriever._apply_recency_tiebreaker`:**
   - `legalrag/retrieval/dense.py` (L207–228) boosts articles with newer `publication_date` inside the top similarity band (`0.01`). Because repealed 2002 Social Security Law (`1055`), un-amended 1997 Labour Law (`1231`), corrupted 2018 Labour Amendment (`11919`), and 2007 Amendment (`694`) are all falsely stamped `"2024"` in the corpus — while Core Codes have `""` and 2015 Road Traffic Law (`148`) has `"2015"` — the recency tiebreaker actively **promotes repealed and misdated laws over genuinely newer or authoritative core codes**.
4. **Source-Link Instability:** 11/28 NCDD `/detail/<id>/download` URLs returned HTTP 500 or timed out on 2026-12-18 (whereas direct `lib.ncdd.gov.kh/storage/...` URLs remained reliably accessible).

---

## 12. Methodological Weaknesses Affecting Retrieval Metrics

1. **No `evaluation_protocol.md` & Undocumented Scale:** `judgments.jsonl` uses integers `{1, 2, 3}` (209 grade-1, 254 grade-2, 220 grade-3) with no written grade definitions, violating the standard 0/1/2 rubric and making NDCG/Precision metrics ambiguous.
2. **Zero Grade-0 (Irrelevant) Judgments:** `0 / 683` rows are Grade 0. Standard pooling and graded IR metrics cannot distinguish explicitly judged irrelevant documents from `UNJUDGED` documents.
3. **No Dev/Test Split & Exact Duplicate Leakage:** There is no deterministic dev/test split. Two exact duplicate pairs exist (`Q#31`/`Q#32` with 14 identical qrels; `Q#55`/`Q#56` with 13 identical qrels), plus three heavily overlapping pairs (`Q#05`/`Q#25`, `Q#07`/`Q#49`, `Q#17`/`Q#44`). Splitting naively will leak identical topics across dev and test.
4. **Multi-Topic "Mega-Queries":** Q#42 (7 constitutional rights), Q#43 (7 labour/NSSF topics, 30 qrels!), Q#57 (6 labour violations, 18 qrels), and Q#58 (6 landlord-tenant issues, 22 qrels) bundle unrelated statutory queries into single prompts, distorting Recall@k and MRR@3 (since no system can fit 20–30 distinct essential articles into `top_k = 5`).
5. **Social-Media Provenance Bias:** All 58 queries originate from `@haylawtalk` TikTok videos (`data/judgement/tiktok_captions.json`), leading to commentary-style non-statutory prompts (Q#02, Q#55, Q#56) and out-of-corpus viral topics (CNY firecrackers, NADR, drones, expired food, teacher cutting hair).
6. **No Automated Validation Script (`validate_ground_truth.py` missing).**

---

## 13. Cases Requiring a Qualified Cambodian Lawyer's Decision (23 / 58 Cases)

A licensed Cambodian legal practitioner must review and adjudicate the following **23 cases** (full per-case rationales in `evaluation/legal_review/case_review.csv`):

- **Superseded / Un-merged Statutory Amendments (6 cases):** Q#01 (`7572833218043399442`), Q#08 (`7627723925627079957`), Q#11 (`7609185981979315477`), Q#15 (`7584080373156646165` — 2025 Art. 33 & Nationality Law citizenship revocation for treason), Q#43 (`7420704941645384978`), Q#57 (`7381023239994215688` — Art. 44 applicability to National ID retention).
- **Out-of-Corpus Special Statutes / Delegated Sub-Decrees & Prakas (9 cases):** Q#16 (`7557248250164694280` — ID/NSSF pawning), Q#17 (`7566520386666417415` — Monogamy Law), Q#21 (`7533858490125733127` — IHL treaties), Q#22 (`7494908168728890631` — Food Safety & Consumer Protection Laws), Q#23 (`7489681575764888840` — Education Law & MoEYS discipline), Q#24 (`7487117167909981448` — Drone regulations), Q#28 (`7463740083384896776` — Gambling Law & firecracker rules), Q#50 (`7398798357054950663` — NSSF voluntary Sub-Decree), Q#51 (`7393974747123436807` — 18% interest cap Prakas), Q#52 (`7391018183219498258` — Traffic fine Sub-Decree & dropped Art. 76). *(10 cases total in this group minus overlap — exact 23 unique IDs listed in `case_review.csv`.)*
- **Unresolved Doctrinal / Judicial Interpretation (7 cases):** Q#06 (`7632879956258721045` — public-place portrait rights under Civil Code Art. 10), Q#20 (`7536416114830527751` — consumer boycott vs CC Arts. 265/496), Q#31 (`7455897294106332423` — one-party participant phone recording under CC Arts. 301/318), Q#34 (`7448128217661164807` — scope of Art. 355 family theft immunity when violence occurs under Art. 357), Q#39 (`7425139757446892808` — hospital fee recovery under Civil Code Art. 735 before principal's knowledge), Q#44 (`7417036552632552712` — property division for unregistered cohabitation), Q#53 (`7388774750887120144` — truth/malice defense for public debt-shaming on Facebook under CC Art. 305).

---

## 14. Recommended Corrections (Prioritized Summary)

Full record-by-record remediation instructions are provided in [`correction_recommendations.md`](file:///c:/Users/NAKSUU/legal-rag/evaluation/legal_review/correction_recommendations.md). Highest-priority actions:

1. **P0 (Immediate Blocker — Corpus Repair):** Re-OCR and repair `148` (restore dropped Art. 76 on PDF p.45, fix `-1` shift on Arts. 77–89, fix Arts. 72/73/75/78), `1` (fix Art. 75 New imprisonment hallucination & fine halving, fix numbering), `1231` (restore truncated Arts. 162/166/167, fix inverted Art. 167 & Art. 26 7-day deadline), `11919` (ingest all 8 amended 2018 Labour Law articles), `17319` (ingest missing Arts. 67–107), apply the 40 Civil Code 2011 amendments from `amendment.json`, quarantine/remove repealed laws (`4044`, `1553`, `1055`), and replace all false `publication_date = "2024"` values.
2. **P0 (Immediate Blocker — Qrels Cleanup):** Remove all 13 `4044` qrels, all superseded `1231`/`148` pre-amendment qrels, and all 20 wrong-article qrels (especially `148-article-74` in Q#52, CC 488/490 in Q#28, `17319-article-48` in Q#50, `5196-article-37` in Q#23); exclude duplicate/advice queries Q#32, Q#55, Q#56; reclassify Q#02, Q#14, Q#28, Q#47 as `not_in_corpus` and scope/tag partial out-of-corpus queries (Q#16, Q#22, Q#23, Q#50, Q#51, Q#52).
3. **P1 (Complete Missing First-Stage Deliverables):** Author `evaluation_protocol.md` (standard 0/1/2 scale, pooling + explicit Grade-0 judgments, deterministic dev/test split without topic leakage), `questions.jsonl`, `qrels.jsonl`, primary-source-verified `answer_gold.jsonl` with verbatim Khmer quotes, `adjudication_log.csv`, and `validate_ground_truth.py`.
4. **P1 (Official Source Archiving & Lawyer Sign-Off):** Replace secondary `khmerlawcode.com` links with Royal Gazette / MoJ / CCC official copies where obtainable, archive local copies of the 11 unavailable NCDD `/download` PDFs when NCDD recovers, and obtain named qualified Cambodian lawyer sign-off on all 23 flagged cases before ever assigning `HUMAN_APPROVED`.

---

## 15. Explicit Limitations

- **Unavailable NCDD `/download` Endpoints (11/28 sources):** On 2026-12-18, `library.ncdd.gov.kh/detail/{297,17204,694,11919,123,12315,17319,975,558,356,9435}/download` returned HTTP 500 or timed out; their PDF contents and SHA-256 hashes could not be independently verified during this session (only `694` and `17319` among these 11 are cited in `judgments.jsonl`).
- **Scope of Complete Amendment Verification:** While major known amendments (2011 Civil Code Implementation Law, 2007/2018/2021 Labour Law Amendments, 2017 Road Traffic Amendment, 2025 Constitution Art. 33 Amendment, 2026 Law on Roads Amendment) were checked, a complete legislative-history sweep of every single article across all 55 corpus documents through December 2026 was not possible from an official consolidated Cambodian Royal Gazette index.
- **No Unaudited Claim Fabrication:** Because `answer_gold.jsonl` was not created, zero gold answers were evaluated; this report evaluates the complete set of submitted files in `evaluation/ground_truth/` (2/2 files, 28/28 sources) and `data/judgement/` (3/3 files, 58/58 queries, 683/683 qrels).
- **Non-Lawyer Review:** Final legal certainty on contested statutory interpretations, implementing Prakas/Sub-Decrees, and current enforceability requires a qualified Cambodian lawyer.
