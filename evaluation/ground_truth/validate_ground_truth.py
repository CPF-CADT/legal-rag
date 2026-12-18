#!/usr/bin/env python3
"""
LegalRAG Ground-Truth Benchmark Validator (v2.0).

Verifies real data, provenance, referential, quotation, split-leakage,
and repealed-law integrity across evaluation/ground_truth/.

NOTE: Passing this validator verifies structural, checksum, referential, and
verbatim-quotation integrity ONLY. It does NOT replace legal certification
by a qualified Cambodian lawyer.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GT_DIR = ROOT / "evaluation" / "ground_truth"

REPEALED_DOC_IDS = {"4044", "1553", "1055"}
VALID_ANSWERABILITY = {
    "answerable",
    "insufficient_evidence",
    "not_in_corpus",
    "historical_only",
    "ambiguous",
}
VALID_SPLITS = {"dev", "test"}
VALID_RELEVANCE = {0, 1, 2}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name} line {idx}: invalid JSON ({exc})") from exc
    return rows


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    required_files = [
        "corpus_manifest.json",
        "source_registry.csv",
        "questions.jsonl",
        "qrels.jsonl",
        "answer_gold.jsonl",
        "adjudication_log.csv",
        "evaluation_protocol.md",
    ]
    for fname in required_files:
        p = GT_DIR / fname
        if not p.exists():
            errors.append(f"Missing required ground-truth deliverable: {p}")

    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        return 1

    # 1. Verify corpus_manifest.json & canonical corpus SHA-256
    manifest = json.loads((GT_DIR / "corpus_manifest.json").read_text(encoding="utf-8"))
    canon_info = manifest["canonical_evaluation_corpus"]
    canon_path = ROOT / canon_info["relative_path"]
    if not canon_path.exists():
        errors.append(f"Canonical corpus missing on disk: {canon_path}")
        print(f"[FAIL] {errors[-1]}")
        return 1

    actual_sha = sha256_file(canon_path)
    if actual_sha != canon_info["sha256"]:
        errors.append(
            f"Corpus SHA-256 mismatch: manifest={canon_info['sha256']} actual={actual_sha}"
        )

    canon: dict[str, dict] = {}
    with open(canon_path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            aid = rec["article_id"]
            if aid in canon:
                errors.append(f"Duplicate article_id in canonical corpus: {aid}")
            canon[aid] = rec

    if len(canon) != canon_info["article_count"]:
        errors.append(
            f"Corpus article count mismatch: manifest={canon_info['article_count']} actual={len(canon)}"
        )

    # 2. Load source_registry.csv
    with open(GT_DIR / "source_registry.csv", encoding="utf-8-sig") as f:
        src_rows = list(csv.DictReader(f))
    src_ids = {r["source_id"] for r in src_rows}
    doc_to_src = {r["document_id"]: r["source_id"] for r in src_rows}
    if len(src_ids) != len(src_rows):
        errors.append("Duplicate source_id in source_registry.csv")
    for r in src_rows:
        if r.get("verification_status", "").upper() == "HUMAN_APPROVED":
            errors.append(f"Forbidden HUMAN_APPROVED status in source_registry.csv: {r['source_id']}")

    # 3. Load & validate questions.jsonl
    questions = load_jsonl(GT_DIR / "questions.jsonl")
    q_by_id: dict[str, dict] = {}
    seen_q_texts: dict[str, str] = {}
    split_clusters: dict[str, set[str]] = defaultdict(set)

    required_q_keys = {
        "query_id",
        "question_km",
        "answerability",
        "expected_behavior",
        "temporal_scope",
        "split",
        "topic_cluster",
        "domain",
        "source_provenance",
        "corpus_defect_flags",
        "human_lawyer_review_required",
    }

    for q in questions:
        missing_k = required_q_keys - set(q.keys())
        if missing_k:
            errors.append(f"questions.jsonl {q.get('query_id')}: missing keys {sorted(missing_k)}")
            continue
        qid = q["query_id"]
        if qid in q_by_id:
            errors.append(f"Duplicate query_id in questions.jsonl: {qid}")
        q_by_id[qid] = q

        qtxt = " ".join(q["question_km"].split())
        if qtxt in seen_q_texts:
            errors.append(f"Duplicate question_km: {qid} duplicates {seen_q_texts[qtxt]}")
        seen_q_texts[qtxt] = qid

        if q["answerability"] not in VALID_ANSWERABILITY:
            errors.append(f"Invalid answerability on {qid}: {q['answerability']}")
        if q["split"] not in VALID_SPLITS:
            errors.append(f"Invalid split on {qid}: {q['split']}")
        split_clusters[q["split"]].add(q["topic_cluster"])

    # Zero cross-split topic cluster leakage
    leaked_clusters = split_clusters["dev"] & split_clusters["test"]
    if leaked_clusters:
        errors.append(f"Cross-split topic_cluster leakage between dev and test: {sorted(leaked_clusters)}")

    # 4. Load & validate qrels.jsonl
    qrels = load_jsonl(GT_DIR / "qrels.jsonl")
    qrels_by_q: dict[str, list[dict]] = defaultdict(list)
    seen_pairs: set[tuple[str, str]] = set()
    required_qrel_keys = {
        "query_id",
        "article_id",
        "relevance",
        "source_id",
        "judgment_basis",
        "human_review_required",
    }

    for r in qrels:
        missing_k = required_qrel_keys - set(r.keys())
        if missing_k:
            errors.append(f"qrels.jsonl row missing keys {sorted(missing_k)}: {r}")
            continue
        qid = r["query_id"]
        aid = r["article_id"]
        rel = r["relevance"]

        if qid not in q_by_id:
            errors.append(f"qrels.jsonl references unknown query_id: {qid}")
            continue
        if aid not in canon:
            errors.append(f"qrels.jsonl references non-existent canonical article_id: {aid} (query {qid})")
            continue
        if (qid, aid) in seen_pairs:
            errors.append(f"Duplicate (query_id, article_id) in qrels.jsonl: ({qid}, {aid})")
        seen_pairs.add((qid, aid))

        if not isinstance(rel, int) or rel not in VALID_RELEVANCE:
            errors.append(f"Invalid relevance grade {rel!r} on ({qid}, {aid}); expected 0, 1, or 2")
            continue

        doc_id = canon[aid]["document_id"]
        if rel > 0 and doc_id in REPEALED_DOC_IDS:
            errors.append(f"CRITICAL: Explicitly repealed doc {doc_id} ({aid}) rated rel={rel} on {qid}")

        ans = q_by_id[qid]["answerability"]
        if ans == "not_in_corpus" and rel > 0:
            errors.append(f"CRITICAL: not_in_corpus query {qid} has positive qrel {aid} (rel={rel})")

        if r["source_id"] and r["source_id"] not in src_ids:
            errors.append(f"qrels.jsonl unknown source_id {r['source_id']} on ({qid}, {aid})")

        if not str(r["judgment_basis"]).strip():
            errors.append(f"Empty judgment_basis on ({qid}, {aid})")

        qrels_by_q[qid].append(r)

    # Check per-query qrel coverage
    for qid, q in q_by_id.items():
        rows = qrels_by_q.get(qid, [])
        rel_counts = Counter(r["relevance"] for r in rows)
        if rel_counts[0] < 2:
            errors.append(f"Query {qid} has fewer than 2 explicit Grade-0 negatives ({rel_counts[0]})")
        if q["answerability"] == "not_in_corpus":
            if rel_counts[1] + rel_counts[2] != 0:
                errors.append(f"not_in_corpus query {qid} must have 0 positive qrels")
        else:
            if rel_counts[2] < 1:
                errors.append(f"Query {qid} ({q['answerability']}) has 0 Grade-2 essential qrels")

    # 5. Load & validate answer_gold.jsonl (incl. 100% verbatim substring verification!)
    golds = load_jsonl(GT_DIR / "answer_gold.jsonl")
    gold_by_id: dict[str, dict] = {}
    total_claims = 0
    required_gold_keys = {
        "query_id",
        "answerability",
        "expected_behavior",
        "temporal_scope",
        "reference_answer_km",
        "claims",
        "mandatory_qualifications_km",
        "forbidden_hallucinations",
        "review_status",
        "human_lawyer_review_required",
    }

    for g in golds:
        missing_k = required_gold_keys - set(g.keys())
        if missing_k:
            errors.append(f"answer_gold.jsonl {g.get('query_id')}: missing keys {sorted(missing_k)}")
            continue
        qid = g["query_id"]
        if qid in gold_by_id:
            errors.append(f"Duplicate query_id in answer_gold.jsonl: {qid}")
        gold_by_id[qid] = g

        if qid not in q_by_id:
            errors.append(f"answer_gold.jsonl unknown query_id: {qid}")
            continue

        if g["answerability"] != q_by_id[qid]["answerability"]:
            errors.append(
                f"Answerability mismatch on {qid}: questions={q_by_id[qid]['answerability']} gold={g['answerability']}"
            )
        if "HUMAN_APPROVED" in str(g["review_status"]).upper():
            errors.append(f"Forbidden HUMAN_APPROVED claim in answer_gold.jsonl: {qid}")

        if not g["reference_answer_km"].strip():
            errors.append(f"Empty reference_answer_km on {qid}")
        if not g["mandatory_qualifications_km"]:
            errors.append(f"Empty mandatory_qualifications_km on {qid}")
        if not g["forbidden_hallucinations"]:
            errors.append(f"Empty forbidden_hallucinations on {qid}")

        pos_aids = {r["article_id"] for r in qrels_by_q.get(qid, []) if r["relevance"] > 0}
        if g["answerability"] == "not_in_corpus":
            if len(g["claims"]) != 0:
                errors.append(f"not_in_corpus query {qid} must have 0 claims in answer_gold.jsonl")
        else:
            if len(g["claims"]) < 1:
                errors.append(f"Query {qid} ({g['answerability']}) must have >=1 claim in answer_gold.jsonl")

        seen_cids: set[str] = set()
        for c in g["claims"]:
            total_claims += 1
            cid = c.get("claim_id", "")
            aid = c.get("article_id", "")
            quote = c.get("exact_quote_km", "")
            if cid in seen_cids:
                errors.append(f"Duplicate claim_id {cid}")
            seen_cids.add(cid)
            if aid not in canon:
                errors.append(f"Claim {cid} references non-existent article_id {aid}")
                continue
            if aid not in pos_aids:
                errors.append(f"Claim {cid} cites {aid} which is not a positive qrel (rel>0) for {qid}")
            doc_id = canon[aid]["document_id"]
            if doc_id in REPEALED_DOC_IDS:
                errors.append(f"CRITICAL: Claim {cid} cites repealed doc {doc_id} ({aid})")
            if not quote or quote not in canon[aid]["text"]:
                errors.append(
                    f"VERBATIM QUOTE MISMATCH on {cid} ({aid}): exact_quote_km is NOT a verbatim substring of canonical corpus text"
                )
            if c.get("source_id") and c["source_id"] not in src_ids:
                errors.append(f"Claim {cid} has unknown source_id {c['source_id']}")
            expected_src = doc_to_src.get(doc_id, "")
            if expected_src and c.get("source_id") != expected_src:
                errors.append(f"Claim {cid} source_id mismatch: got {c.get('source_id')}, expected {expected_src}")

    if set(gold_by_id.keys()) != set(q_by_id.keys()):
        errors.append(
            f"query_id set mismatch between questions.jsonl and answer_gold.jsonl: "
            f"missing_in_gold={sorted(set(q_by_id) - set(gold_by_id))}, "
            f"extra_in_gold={sorted(set(gold_by_id) - set(q_by_id))}"
        )

    # 6. Load & validate adjudication_log.csv
    with open(GT_DIR / "adjudication_log.csv", encoding="utf-8-sig") as f:
        adj_rows = list(csv.DictReader(f))
    adj_by_id = {}
    for r in adj_rows:
        qid = r["query_id"]
        if qid in adj_by_id:
            errors.append(f"Duplicate query_id in adjudication_log.csv: {qid}")
        adj_by_id[qid] = r
        if "HUMAN_APPROVED" in r.get("review_status", "").upper():
            errors.append(f"Forbidden HUMAN_APPROVED claim in adjudication_log.csv: {qid}")

    missing_in_adj = set(q_by_id.keys()) - set(adj_by_id.keys())
    if missing_in_adj:
        errors.append(f"Active queries missing from adjudication_log.csv: {sorted(missing_in_adj)}")

    excluded_rows = [r for r in adj_rows if r["action_taken"] == "EXCLUDED"]
    for r in excluded_rows:
        if r["query_id"] in q_by_id:
            errors.append(f"Excluded query {r['query_id']} still present in questions.jsonl")

    # Check qrel counts match adjudication_log.csv
    for qid in q_by_id:
        c = Counter(r["relevance"] for r in qrels_by_q.get(qid, []))
        ar = adj_by_id[qid]
        if (
            int(ar["cleaned_grade2_count"]) != c[2]
            or int(ar["cleaned_grade1_count"]) != c[1]
            or int(ar["cleaned_grade0_count"]) != c[0]
        ):
            errors.append(f"Adjudication qrel count mismatch for {qid}")

    # 7. Report summary
    print("=" * 72)
    print("LegalRAG Ground-Truth Benchmark Validator (v2.0)")
    print("=" * 72)
    print(f"Canonical corpus   : {canon_info['relative_path']}")
    print(f"Corpus SHA-256     : {actual_sha} [MATCH]")
    print(f"Canonical articles : {len(canon)}")
    print(f"Source records     : {len(src_rows)}")
    print(f"Active questions   : {len(questions)} (dev={sum(1 for q in questions if q['split']=='dev')}, test={sum(1 for q in questions if q['split']=='test')})")
    print(f"Excluded logged    : {len(excluded_rows)}")
    print(f"Answerability dist : {dict(Counter(q['answerability'] for q in questions))}")
    print(f"Topic clusters     : dev={len(split_clusters['dev'])}, test={len(split_clusters['test'])}, overlap={len(leaked_clusters)}")
    print(f"Total qrels        : {len(qrels)} {dict(Counter(r['relevance'] for r in qrels))}")
    print(f"Gold answers       : {len(golds)} (total verbatim-verified claims: {total_claims})")
    print(f"Human lawyer queue : {sum(1 for q in questions if q['human_lawyer_review_required'])}/{len(questions)} active cases")
    print(f"Errors             : {len(errors)}")
    print(f"Warnings           : {len(warnings)}")
    print("=" * 72)

    if warnings:
        for w in warnings:
            print(f"[WARN] {w}")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        return 1

    print("[PASS] All structural, checksum, referential, split-leakage, repealed-law, and verbatim-quotation checks passed.")
    print("[NOTE] Benchmark status remains 'ai_draft_pending_human_lawyer_approval' until certified by a qualified Cambodian lawyer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
