"""Phase 2 data cleaning for data/articles.jsonl.

Input : data/articles.jsonl            (4,878 records, 49 documents)
Output: data/articles.clean.jsonl      searchable records only
        data/articles.excluded.jsonl   removed records, each with a reason (audit trail)
        data/articles.changes.jsonl    per-source before/after mapping with text hashes
        data/cleaning_report.json      counts per rule, per document
        data/document_status.csv       one row per document, legal-status candidates
        docs/duplicates.md             repeated source article numbers for review

Nothing is deleted silently: every dropped record goes to articles.excluded.jsonl,
every changed number keeps its original in `article_number_raw`, and repeated source
article numbers are preserved and reported without renumbering.

Run from the repo root:
    python data-pipeline/clean_articles/clean_articles.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

KHMER_DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")
WORD_NUMBERS = {"មួយ": 1, "ពីរ": 2, "បី": 3, "បួន": 4, "ប្រាំ": 5,
                "ប្រាំមួយ": 6, "ប្រាំពីរ": 7, "ប្រាំបី": 8, "ប្រាំបួន": 9, "ដប់": 10}

ROMAN_RE = re.compile(r"^\s*[ivxlcdm]+\s*$", re.I)
TOC_RE = re.compile(r"^\s*ជំពូក\s*[០-៩0-9]+\s*[:：]\s*[^\n]{1,80}?\s[០-៩0-9]+\s*$")
ROYAL_PREAMBLE_RE = re.compile(r"ព្រះរាជក្រម[\s\S]{0,120}យើង[\s\S]{0,40}ព្រះករុណា")
PROMULGATION_HEADER_RE = re.compile(r"ដែលត្រូវប្រកាសឱ្យប្រើដោយព្រះរាជក្រម")
URGENCY_BOILERPLATE_RE = re.compile(r"^\s*ច្បាប់នេះ\s*ត្រូវបានប្រកាសជា(?:ការ)?ប្រញាប់\s*[៖:]?\s*$")
FRONT_HEADING_RE = re.compile(r"^\s*(កថាមុខ|អនុម័តដោយ)")
LIST_ITEM_START_RE = re.compile(r"^\s*\([ក-អ]\)")
RUNNING_HEADER_RE = re.compile(r"^[^\n]{0,60}ទំព័រ\s*[០-៩0-9]+\s*$")
PRINCIPLE_HEADING_RE = re.compile(r"^\s*គោលការណ៍(?:ទី)?\s*[០-៩0-9]+\s*៖")
NUMBERED_PARA_RE = re.compile(r"^\s*([០-៩0-9]{1,3})\s*[\.\)]\s+\S")
KRAM_CODE_RE = re.compile(r"នស/រកម/([០-៩0-9]{2})([០-៩0-9]{2})/([០-៩0-9]{3})")
YEAR_IN_TITLE_RE = re.compile(r"(?:\(|ឆ្នាំ\s*)([០-៩0-9]{4})")

MAX_SKIP = 12              # numbers a document may legitimately skip between neighbouring records
MAX_EXTRA = 2              # extra records (split articles) tolerated before the offset must recover
OFFSET_CHANGE_COST = 6     # each change of (label - index) offset costs this many records of chain length
CONFUSABLE = {"3": "5", "5": "39", "9": "5"}   # visually similar Khmer digits (៣ ៥ ៩) after ASCII mapping
MAX_RECORD_CHARS = 6000    # records longer than this are split
SPLIT_WINDOW = 3500        # target size when no headings exist


def to_int(value) -> int | None:
    if isinstance(value, int):
        return value
    s = str(value or "").translate(KHMER_DIGITS).strip()
    if s.isdigit():
        return int(s)
    return WORD_NUMBERS.get(str(value).strip())


def position(row: dict) -> int:
    tail = row["article_id"].rsplit("-", 1)[-1]
    return int(tail) if tail.isdigit() else 0


def runs_of(labels: list[int | None]) -> list[tuple[int, int]]:
    """Maximal index ranges (start, end inclusive) where label[i] == label[i-1] + 1."""
    out, start = [], 0
    for i in range(1, len(labels) + 1):
        ok = (i < len(labels) and labels[i] is not None and labels[i - 1] is not None
              and labels[i] == labels[i - 1] + 1)
        if not ok:
            out.append((start, i - 1))
            start = i
    return out


# ---------------------------------------------------------------- step 1: junk / front matter
def classify_front_matter(records: list[dict]) -> tuple[list[dict], list[dict]]:
    body, excluded = [], []
    first_one = next((i for i, r in enumerate(records[:10]) if to_int(r["article_number"]) == 1), None)
    for i, r in enumerate(records):
        text = r["text"].strip()
        reason = None
        if ROMAN_RE.fullmatch(text):
            reason = "roman_page_marker"
        elif TOC_RE.fullmatch(text):
            reason = "table_of_contents_line"
        elif ROYAL_PREAMBLE_RE.search(text[:400]):
            reason = "royal_promulgation_preamble"
        elif PROMULGATION_HEADER_RE.search(text[:300]) and len(text) < 300:
            reason = "promulgation_header"
        elif URGENCY_BOILERPLATE_RE.match(text):
            reason = "urgency_clause_boilerplate"
        elif FRONT_HEADING_RE.match(text):
            reason = "front_matter_heading"
        elif first_one is not None and i < first_one and to_int(r["article_number"]) != 1:
            reason = "before_first_article"
        if reason:
            excluded.append({**r, "excluded_reason": reason})
        else:
            body.append(dict(r))
    return body, excluded


# ---------------------------------------------------------------- step 2: orphan fragments
def merge_orphan_fragments(body: list[dict]) -> int:
    merged, i = 0, 1
    while i < len(body):
        cur, prev = body[i], body[i - 1]
        n, pn = to_int(cur["article_number"]), to_int(prev["article_number"])
        if LIST_ITEM_START_RE.match(cur["text"]) and n is not None and pn is not None and n != pn + 1:
            prev["text"] = prev["text"].rstrip() + "\n" + cur["text"].lstrip()
            prev.setdefault("clean_flags", []).append(f"merged_fragment:{cur['article_id']}")
            del body[i]
            merged += 1
        else:
            i += 1
    return merged


# ---------------------------------------------------------------- step 3: parts + number repair
def split_parts(body: list[dict]) -> list[list[dict]]:
    parts, cur, prev_n = [], [], None
    for r in body:
        n = to_int(r["article_number"])
        if cur and n == 1 and prev_n is not None and prev_n >= 5:
            parts.append(cur)
            cur = []
        cur.append(r)
        if n is not None:
            prev_n = n
    if cur:
        parts.append(cur)
    return parts


def best_chain(labels: list[int | None]) -> list[int]:
    """Longest chain of records whose labels increase and whose (label - index) offset
    never drops by more than MAX_EXTRA or rises by more than MAX_SKIP.
    A label that jumps far ahead and later comes back (OCR/parse error) breaks the offset
    rule, so the genuine sequence wins even when the bad run is longer."""
    n = len(labels)
    best = [1] * n
    prev = [-1] * n
    for j in range(n):
        if labels[j] is None:
            best[j] = 0
            continue
        oj = labels[j] - j
        for i in range(j):
            if labels[i] is None or labels[i] >= labels[j]:
                continue
            delta = oj - (labels[i] - i)
            if not (-MAX_EXTRA <= delta <= MAX_SKIP):
                continue
            score = best[i] + 1 - (OFFSET_CHANGE_COST if delta else 0)
            if score > best[j]:
                best[j], prev[j] = score, i
    end = max(range(n), key=lambda k: best[k])
    chain = []
    while end != -1:
        chain.append(end)
        end = prev[end]
    return chain[::-1]


def digit_variants(label: int) -> list[int]:
    s = str(label)
    out = set()
    for pos, ch in enumerate(s):
        for alt in CONFUSABLE.get(ch, ""):
            out.add(int(s[:pos] + alt + s[pos + 1:]))
    return sorted(out)


def anchors_before(trusted: list[bool], idx: int) -> list[int]:
    return [k for k in range(idx) if trusted[k]]


def anchors_after(trusted: list[bool], idx: int) -> list[int]:
    return [k for k in range(idx + 1, len(trusted)) if trusted[k]]


def repair_part(recs: list[dict], amending: bool = False) -> Counter:
    stats: Counter = Counter()
    labels = [to_int(r["article_number"]) for r in recs]
    for r, n in zip(recs, labels):
        r["article_number_raw"] = r["article_number"]
        r["article_number"] = n
        r["number_status"] = "ok"
    if all(n is None for n in labels):
        for r in recs:
            r["number_status"] = "unresolved"
            stats["unresolved"] += 1
        return stats

    if amending:
        # amending laws cite the article numbers of another law: keep any label that still increases
        chain = []
        last = 0
        for i, n in enumerate(labels):
            if n is not None and n > last:
                chain.append(i)
                last = n
        for r in recs:
            r.setdefault("clean_flags", []).append("amending_provision")
    else:
        chain = best_chain(labels)
    trusted = [False] * len(recs)
    for i in chain:
        trusted[i] = True

    i = 0
    while i < len(recs):
        if trusted[i]:
            i += 1
            continue
        j = i
        while j < len(recs) and not trusted[j]:
            j += 1
        left = i - 1 if i > 0 and trusted[i - 1] else None
        right = j if j < len(recs) else None
        loose = list(range(i, j))
        lo = labels[left] if left is not None else 0
        hi = labels[right] if right is not None else None
        if hi is not None and hi - lo - 1 == len(loose):
            # exactly as many records as missing numbers between two trusted anchors
            for k, idx in enumerate(loose):
                recs[idx]["article_number"], recs[idx]["number_status"] = lo + 1 + k, "gap_filled"
                stats["gap_filled"] += 1
            i = j
            continue
        # sparse documents legitimately skip numbers: keep labels that still increase inside the
        # window, unless the window cannot hold that many records (pigeonhole => some label is wrong)
        fits = hi is None or len(loose) <= hi - lo - 1
        last, accepted = lo, set()
        if fits:
            for idx in loose:
                n = labels[idx]
                if n is not None and n > last and n - last - 1 <= MAX_SKIP and (hi is None or n < hi):
                    accepted.add(idx)
                    last = n
        for idx in loose:
            if idx in accepted:
                stats["monotone_kept"] += 1
                continue
            raw = labels[idx]
            prev_ok = max((labels[k] for k in accepted | set(anchors_before(trusted, idx)) if k is not None and labels[k] is not None and k < idx), default=lo)
            next_ok = min((labels[k] for k in accepted | set(anchors_after(trusted, idx)) if labels[k] is not None and k > idx), default=hi)
            tight = next_ok is not None and next_ok - prev_ok <= MAX_SKIP + 2
            cands = [c for c in digit_variants(raw) if prev_ok < c < next_ok] if raw and tight else []
            if fits and len(cands) == 1:
                recs[idx]["article_number"], recs[idx]["number_status"] = cands[0], "digit_repaired"
                stats["digit_repaired"] += 1
            else:
                recs[idx]["article_number"], recs[idx]["number_status"] = None, "unresolved"
                stats["unresolved"] += 1
        i = j
    return stats


def split_trailing_restart(recs: list[dict]) -> list[list[dict]]:
    """A trailing run of unresolved records whose raw labels increase and start below the
    document's last trusted label is a second numbering sequence (amending provisions)."""
    tail = []
    for r in reversed(recs):
        if r["number_status"] != "unresolved":
            break
        tail.append(r)
    tail.reverse()
    if len(tail) < 3:
        return [recs]
    raw = [to_int(r["article_number_raw"]) for r in tail]
    last_trusted = max((r["article_number"] for r in recs if r["number_status"] in ("ok", "gap_filled")
                        and r["article_number"] is not None), default=None)
    increasing = all(a is not None and b is not None and 0 < b - a <= 2 for a, b in zip(raw, raw[1:]))
    if increasing and last_trusted is not None and raw[0] < last_trusted:
        head = recs[: len(recs) - len(tail)]
        for r, n in zip(tail, raw):
            r["article_number"], r["number_status"] = n, "restart_part"
        return [head, tail]
    return [recs]


# ---------------------------------------------------------------- step 4: oversized records
def strip_running_headers(text: str) -> tuple[str, int]:
    lines = text.split("\n")
    kept = [ln for ln in lines if not RUNNING_HEADER_RE.fullmatch(ln.strip())]
    return "\n".join(kept), len(lines) - len(kept)


def pack_paragraphs(text: str, window: int) -> list[str]:
    pieces, cur = [], ""
    for line in text.split("\n"):
        if cur and len(cur) + len(line) > window and cur.rstrip().endswith(("។", "៕", ":", "៖")):
            pieces.append(cur.strip())
            cur = ""
        cur += line + "\n"
    if cur.strip():
        pieces.append(cur.strip())
    return pieces


def principle_number(piece: str) -> int | None:
    m = re.match(r"^\s*គោលការណ៍(?:ទី)?\s*([០-៩0-9]+)", piece)
    return to_int(m.group(1)) if m else None


def split_oversized(text: str) -> tuple[list[str], str]:
    lines = text.split("\n")
    heads = [i for i, ln in enumerate(lines) if PRINCIPLE_HEADING_RE.match(ln)]
    if len(heads) >= 3:
        cuts = heads + [len(lines)]
        pre = "\n".join(lines[: heads[0]]).strip()
        pieces = ["\n".join(lines[a:b]).strip() for a, b in zip(cuts, cuts[1:])]
        if pre:
            pieces[0] = pre + "\n" + pieces[0]
        return pieces, "principle_headings"
    paras = [(i, to_int(m.group(1))) for i, ln in enumerate(lines) if (m := NUMBERED_PARA_RE.match(ln))]
    seq, expect = [], 1
    for i, n in paras:
        if n == expect:
            seq.append(i)
            expect += 1
    if len(seq) >= 5:
        cuts = seq + [len(lines)]
        pre = "\n".join(lines[: seq[0]]).strip()
        pieces = ["\n".join(lines[a:b]).strip() for a, b in zip(cuts, cuts[1:])]
        if pre:
            pieces.insert(0, pre)
        return pieces, "numbered_paragraphs"
    return pack_paragraphs(text, SPLIT_WINDOW), "size_window"


def merge_small(pieces: list[str], floor: int = 200) -> list[str]:
    out: list[str] = []
    for p in pieces:
        if out and len(out[-1]) < floor:
            out[-1] += "\n" + p
        else:
            out.append(p)
    return out


# ---------------------------------------------------------------- step 5: document status candidates
def enacted_year(title: str, preamble: str, texts: list[str]) -> tuple[int | None, str]:
    m = YEAR_IN_TITLE_RE.search(title.translate(KHMER_DIGITS))
    if m:
        return int(m.group(1)), "title"
    for blob, src in ((title, "title_kram_code"), (preamble or "", "preamble_kram_code")):
        k = KRAM_CODE_RE.search(blob)
        if k:
            yy = int(k.group(2).translate(KHMER_DIGITS))
            return (1900 + yy if yy >= 50 else 2000 + yy), src
    return None, ""


def family_key(title: str) -> str:
    t = re.sub(r"[\u200b-\u200f\ufeff]", "", title).translate(KHMER_DIGITS)
    t = re.sub(r"\(.*?\)", " ", t)
    t = re.sub(r"វិសោធនកម្ម|ស្តីពី|ស្ដីពី|ច្បាប់|\d{4}|ឆ្នាំ", " ", t)
    return re.sub(r"\s+", "", t)


def build_status(docs: dict[str, list[dict]], source_csv: Path) -> list[dict]:
    src = {}
    if source_csv.exists():
        with source_csv.open(encoding="utf-8-sig") as fh:
            src = {r["document_id"]: r for r in csv.DictReader(fh)}
    rows = []
    for doc_id, recs in docs.items():
        title = recs[0]["title"]
        year, how = enacted_year(title, recs[0].get("preamble", ""), [r["text"] for r in recs[:3]])
        is_amendment = "វិសោធនកម្ម" in title
        rows.append({"document_id": doc_id, "title": title, "n_articles": len(recs),
                     "family_key": family_key(title), "enacted_year": year or "", "year_source": how,
                     "is_amendment": is_amendment, "amends_candidates": "", "source_csv_status": src.get(doc_id, {}).get("legal_status", "not_in_csv"),
                     "legal_status": "unknown", "superseded_by": "", "evidence": "", "review_required": True})
    fam = defaultdict(list)
    for r in rows:
        r["has_newer_full_text_in_corpus"] = False
        if r["family_key"]:
            fam[r["family_key"]].append(r)
    for members in fam.values():
        full = sorted((m for m in members if not m["is_amendment"] and m["enacted_year"]),
                      key=lambda m: int(m["enacted_year"]))
        for older, newer in zip(full, full[1:]):
            if int(older["enacted_year"]) < int(newer["enacted_year"]):
                older["legal_status"] = "superseded_candidate"
                older["superseded_by"] = newer["document_id"]
                older["evidence"] = (f"same title family; enacted {older['enacted_year']} < {newer['enacted_year']} "
                                     f"(doc {newer['document_id']}); confirm the repeal clause manually")
        bases = [m for m in members if not m["is_amendment"]]
        for m in members:
            if m["is_amendment"] and bases:
                m["amends_candidates"] = ";".join(b["document_id"] for b in bases)
        for m in full[:-1]:
            m["has_newer_full_text_in_corpus"] = True
    for r in rows:
        r.setdefault("amends_candidates", "")
    return rows


# ---------------------------------------------------------------- main
def rebuild_search_text(r: dict) -> str:
    num = "" if r["article_number"] is None else str(r["article_number"])
    return "\n".join(x for x in (r["title"], num, r["text"]) if x)


def duplicate_number_groups(rows: list[dict]) -> dict[tuple[str, str], list[dict]]:
    """Return document/article-number groups repeated in the source records."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        number = to_int(row.get("article_number"))
        if number is not None:
            groups[(str(row["document_id"]), str(number))].append(row)
    return {key: members for key, members in groups.items() if len(members) > 1}


def write_duplicate_report(path: Path, groups: dict[tuple[str, str], list[dict]]) -> None:
    """Write a review-only report of repeated source labels; do not change the labels."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Repeated article numbers",
        "",
        f"Found **{len(groups)}** repeated document/article-number pairs in `data/articles.jsonl`.",
        "These are a review list only. The cleaning pipeline preserves each source `article_number`.",
        "",
        "| Document ID | Article number | Source records |",
        "| --- | ---: | --- |",
    ]
    for (document_id, number), members in sorted(groups.items(), key=lambda item: (item[0][0], int(item[0][1]))):
        record_ids = ", ".join(str(row.get("article_id", "")) for row in members)
        safe_document_id = document_id.replace("|", "\\|")
        safe_record_ids = record_ids.replace("|", "\\|")
        lines.append(f"| {safe_document_id} | {number} | {safe_record_ids} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_change_log(path: Path, rows: list[dict], clean: list[dict], excluded: list[dict]) -> int:
    """Log each source mapping and change reason, with text hashes and previews."""
    def snapshot(row: dict) -> dict:
        snapshot_row = {key: value for key, value in row.items()
                        if key not in {"text", "search_text", "preamble"}}
        for key in ("text", "search_text", "preamble"):
            value = str(row.get(key, ""))
            snapshot_row[f"{key}_chars"] = len(value)
            snapshot_row[f"{key}_sha256"] = hashlib.sha256(value.encode("utf-8")).hexdigest()
            if value:
                snapshot_row[f"{key}_preview"] = value[:160]
        return snapshot_row

    clean_by_source: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in clean:
        clean_by_source[(str(row["document_id"]), str(row.get("parent_article_id", "")))].append(row)
    excluded_by_source = {
        (str(row["document_id"]), str(row["article_id"])): row for row in excluded
    }
    merged_into: dict[tuple[str, str], str] = {}
    for row in clean:
        for flag in row.get("clean_flags", []):
            if str(flag).startswith("merged_fragment:"):
                merged_id = str(flag).split(":", 1)[1]
                merged_into[(str(row["document_id"]), merged_id)] = str(row.get("parent_article_id", ""))

    path.parent.mkdir(parents=True, exist_ok=True)
    events = 0
    with path.open("w", encoding="utf-8") as stream:
        for original in rows:
            key = (str(original["document_id"]), str(original["article_id"]))
            removed = excluded_by_source.get(key)
            outputs = clean_by_source.get(key, [])
            if removed is not None:
                event = {"action": "removed", "source_article_id": key[1],
                         "reason": removed["excluded_reason"], "before": snapshot(original), "after": None}
            elif key in merged_into:
                parent_id = merged_into[key]
                parent_outputs = clean_by_source.get((key[0], parent_id), [])
                event = {"action": "merged", "source_article_id": key[1],
                         "merged_into": parent_id, "before": snapshot(original),
                         "after": [snapshot(row) for row in parent_outputs]}
            else:
                event = {"action": "split" if len(outputs) > 1 else "cleaned",
                         "source_article_id": key[1], "before": snapshot(original),
                         "after": [snapshot(row) for row in outputs]}
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")
            events += 1
    return events


def run(root: Path) -> dict:
    src = root / "data" / "articles.jsonl"
    rows = [json.loads(line) for line in src.open(encoding="utf-8")]
    by_doc: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_doc[r["document_id"]].append(r)

    repeated_numbers = duplicate_number_groups(rows)
    write_duplicate_report(root / "docs" / "duplicates.md", repeated_numbers)
    clean, excluded = [], []
    report = {"input_records": len(rows), "rules": Counter(), "per_document": {}}
    clean_by_doc: dict[str, list[dict]] = {}

    for doc_id, recs in by_doc.items():
        recs.sort(key=position)
        body, drops = classify_front_matter(recs)
        for d in drops:
            report["rules"][f"excluded:{d['excluded_reason']}"] += 1
        excluded.extend(drops)
        report["rules"]["merged_fragment"] += merge_orphan_fragments(body)

        final_parts: list[list[dict]] = []
        for part in split_parts(body):
            amending = "វិសោធនកម្ម" in recs[0]["title"] or recs[0]["title"].lstrip().startswith("ព្រះរាជក្រម")
            report["rules"].update({f"number:{k}": v for k, v in repair_part(part, amending).items()})
            final_parts.extend(split_trailing_restart(part))
        report["rules"]["extra_parts"] += max(0, len(final_parts) - 1)

        out_doc = []
        for part_index, part in enumerate(final_parts, start=1):
            number_occurrences: Counter[str] = Counter()
            for k, r in enumerate(part):
                r["part_index"] = part_index
                n = r["article_number"]
                source_number = to_int(r.get("article_number_raw", n))
                if source_number is not None and (doc_id, str(source_number)) in repeated_numbers:
                    # Keep a repeated source number exactly as provided; only annotate it.
                    n = r["article_number"] = r.get("article_number_raw", n)
                    r["number_status"] = "repeated_number"
                    report["rules"]["number:repeated_kept"] += 1
                base_uid = f"{doc_id}:p{part_index}:" + (f"a{n}" if n is not None else f"i{position(r)}")
                number_key = str(to_int(n)) if n is not None else f"i{position(r)}"
                number_occurrences[number_key] += 1
                if number_occurrences[number_key] > 1:
                    base_uid += f":repeat{number_occurrences[number_key]}"
                text, removed = strip_running_headers(r["text"])
                if removed:
                    r["text"] = text
                    r.setdefault("clean_flags", []).append(f"running_headers_removed:{removed}")
                    report["rules"]["running_header_lines_removed"] += removed
                pieces = [r["text"]]
                if len(r["text"]) > MAX_RECORD_CHARS:
                    pieces, how = split_oversized(r["text"])
                    pieces = merge_small([p for p in pieces if p.strip()])
                    report["rules"][f"split_oversized:{how}"] += 1
                    r.setdefault("clean_flags", []).append(f"split:{how}:{len(pieces)}")
                for sub, piece in enumerate(pieces, start=1):
                    rec = dict(r)
                    rec["text"] = piece
                    rec["parent_article_id"] = r["article_id"]
                    rec["article_uid"] = base_uid if len(pieces) == 1 else f"{base_uid}#{sub}"
                    rec["sub_index"] = sub if len(pieces) > 1 else None
                    if len(pieces) > 1 and (pn := principle_number(piece)) is not None:
                        rec["article_number"], rec["number_status"] = pn, "number_from_heading"
                        rec["article_uid"] = f"{doc_id}:p{part_index}:a{pn}"
                        rec["sub_index"] = None
                    rec["article_id"] = rec["article_uid"]
                    rec["search_text"] = rebuild_search_text(rec)
                    rec["normalization_version"] = str(r.get("normalization_version", "")) + "+clean-v2"
                    out_doc.append(rec)
        clean_by_doc[doc_id] = out_doc
        clean.extend(out_doc)

    # exact duplicate texts inside one document (cross-document repeats are legitimate: same treaty text)
    dup_groups = 0
    for doc_id, recs in clean_by_doc.items():
        groups = defaultdict(list)
        for r in recs:
            if len(r["text"]) > 80:
                groups[re.sub(r"\s+", "", r["text"])].append(r)
        for g in groups.values():
            if len(g) > 1:
                dup_groups += 1
                for r in g[1:]:
                    r.setdefault("clean_flags", []).append(f"duplicate_text_of:{g[0]['article_uid']}")
    report["rules"]["intra_document_duplicate_text_groups"] = dup_groups

    status = build_status(clean_by_doc, root / "data" / "khmer_legals_source.csv")
    status_by_id = {s["document_id"]: s for s in status}
    for r in clean:
        s = status_by_id[r["document_id"]]
        r["legal_status"] = s["legal_status"]
        r["enacted_year"] = s["enacted_year"] or None
        r["is_searchable"] = True

    change_log_count = write_change_log(root / "data" / "articles.changes.jsonl", rows, clean, excluded)

    with (root / "data" / "articles.clean.jsonl").open("w", encoding="utf-8") as fh:
        for r in clean:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (root / "data" / "articles.excluded.jsonl").open("w", encoding="utf-8") as fh:
        for r in excluded:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (root / "data" / "document_status.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(status[0].keys()))
        w.writeheader()
        w.writerows(status)

    lens = [len(r["text"]) for r in clean]
    report.update({
        "clean_records": len(clean), "excluded_records": len(excluded),
        "max_text_chars": max(lens), "median_text_chars": statistics.median(lens),
        "number_status": dict(Counter(r["number_status"] for r in clean)),
        "records_without_number": sum(1 for r in clean if r["article_number"] is None),
        "unresolved_by_document": dict(Counter(r["document_id"] for r in clean if r["number_status"] == "unresolved")),
        "uid_collisions": len(clean) - len({r["article_uid"] for r in clean}),
        "repeated_article_number_groups": len(repeated_numbers),
        "change_log_events": change_log_count,
        "rules": dict(report["rules"]),
    })
    (root / "data" / "cleaning_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path.cwd())
    print(json.dumps(run(ap.parse_args().root), ensure_ascii=False, indent=2))
