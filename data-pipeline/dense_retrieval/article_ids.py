"""Stable source-record IDs derived from legal article numbers."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence


def article_record_ids(document_id: str, article_numbers: Sequence[object]) -> list[str]:
    """Build unique IDs using declared article numbers, retaining ordinals for duplicates."""
    normalized = [str(value).strip() if value is not None else "" for value in article_numbers]
    counts = Counter(value for value in normalized if value)
    seen: Counter[str] = Counter()
    result: list[str] = []
    for ordinal, number in enumerate(normalized, start=1):
        if not number:
            result.append(f"{document_id}-record-{ordinal}")
            continue
        seen[number] += 1
        suffix = f"-record-{ordinal}" if counts[number] > 1 else ""
        result.append(f"{document_id}-article-{number}{suffix}")
    return result
