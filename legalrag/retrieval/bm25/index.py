"""Saved BM25S index format and snapshot locking."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from fcntl import LOCK_EX, LOCK_SH, flock
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
MANIFEST_FILE = "manifest.json"
ARTICLE_IDS_FILE = "article_ids.json"


@contextmanager
def index_lock(index_dir: Path, *, exclusive: bool = False) -> Iterator[None]:
    """Keep a reader's snapshot in place until it has loaded the index."""
    descriptor = os.open(index_dir, os.O_RDONLY | os.O_DIRECTORY)
    try:
        flock(descriptor, LOCK_EX if exclusive else LOCK_SH)
        yield
    finally:
        os.close(descriptor)


def corpus_sha256(articles: dict[str, dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for article in articles.values():
        digest.update(json.dumps(article, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()
