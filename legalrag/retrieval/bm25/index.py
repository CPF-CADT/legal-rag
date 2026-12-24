"""Saved BM25S index format and snapshot locking."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from ..index_lock import index_lock as index_lock

SCHEMA_VERSION = 1
MANIFEST_FILE = "manifest.json"
ARTICLE_IDS_FILE = "article_ids.json"
REFERENCE_INDEX_FILE = "article-references.json"
REFERENCE_INDEX_SCHEMA_VERSION = 1


def corpus_sha256(articles: dict[str, dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for article in articles.values():
        digest.update(json.dumps(article, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()
