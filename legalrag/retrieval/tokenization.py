"""Khmer word segmentation shared by retrieval and the data notebooks."""

from __future__ import annotations

from pathlib import Path
from threading import Lock

import regex

SCRIPT_RUN = regex.compile(r"[\p{Script=Khmer}\p{M}]+|[^\p{Script=Khmer}\p{M}\s]+")
KHMER = regex.compile(r"\p{Script=Khmer}")
_TOKENIZER_LOCK = Lock()


def khmer_word_tokens(text: str) -> list[str]:
    from khmernltk import word_tokenize

    tokens = []
    for run in SCRIPT_RUN.findall(text):
        if KHMER.search(run):
            # Khmer-NLTK shares one mutable CRF tagger across requests.
            with _TOKENIZER_LOCK:
                words = word_tokenize(run, return_tokens=True)
            tokens.extend(word.strip() for word in words if word.strip())
        else:
            tokens.append(run)
    return tokens


def read_stopwords(path: Path) -> frozenset[str]:
    """Read one word per line, ignoring blank lines and comments."""
    words = {
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    if any(len(word.split()) != 1 for word in words):
        raise ValueError("Stopword entries must contain one token per line")
    return frozenset(words)
