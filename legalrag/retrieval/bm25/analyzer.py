"""Turn article text and search queries into the same kind of tokens."""

from __future__ import annotations

import hashlib
import unicodedata
from collections.abc import Mapping, Sequence
from functools import partial
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
from typing import Any

from legalrag.retrieval import normalization
from legalrag.retrieval.cleaning import KHMER_DIGITS
from legalrag.retrieval.normalization import normalize_khmer

regex = import_module("regex")

TOKENIZERS = ("khmercut", "khmernltk", "syllable_ngrams")
DEFAULT_STOPWORDS = Path(__file__).with_name("stopwords_km.txt")
CONTEXT_FIELDS = ("title", "article_number", "chapter_title", "section_title")
SPELLING_MAP = {"សំរាក": "សម្រាក"}
DIGIT_BOUNDARY_PATTERN = r"(?<=[\p{L}\p{M}])(?=[0-9])|(?<=[0-9])(?=[\p{L}\p{M}])"
# A base consonant or independent vowel, optional coeng stacks, and attached marks.
# This is an orthographic approximation, not a pronunciation model.
SYLLABLE_PATTERN = r"[ក-ឳ](?:្[ក-ឳ]|[឴-៑៓៝])*|."
SCRIPT_RUN_PATTERN = r"[\p{Script=Khmer}\p{M}]+|[^\p{Script=Khmer}\p{M}\s]+"


def _normalized_code_sha256(source: bytes) -> str:
    """Hash source independent of Windows or Unix newline encoding."""
    return hashlib.sha256(source.replace(b"\r\n", b"\n")).hexdigest()


def read_stopwords(path: Path) -> frozenset[str]:
    """Read one word per line, ignoring blank and comment lines."""
    words = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if any(len(word.split()) != 1 for word in words):
        raise ValueError("Stopword entries must contain one token per line")
    return frozenset(words)


def fold_digits(text: str) -> str:
    """Convert Khmer digits to ASCII and separate digit runs from letters and marks."""
    return regex.sub(DIGIT_BOUNDARY_PATTERN, " ", text.translate(KHMER_DIGITS))


def strip_punctuation(text: str) -> str:
    """Replace Unicode punctuation and symbols with spaces."""
    return "".join(" " if unicodedata.category(char)[0] in {"P", "S"} else char for char in text)


def context_text(article: Mapping[str, Any]) -> str:
    """Join the law title, article number, chapter and section, skipping empty values."""
    number = article.get("article_number")
    values = [
        article.get("title"),
        f"មាត្រា {number}" if number is not None else None,
        article.get("chapter_title"),
        article.get("section_title"),
    ]
    return " | ".join(str(value).strip() for value in values if value and str(value).strip())


def syllable_ngrams(text: str, minimum: int, maximum: int) -> list[str]:
    """Emit overlapping Khmer syllable n-grams; keep Latin and digit runs whole."""
    tokens: list[str] = []
    for run in regex.findall(SCRIPT_RUN_PATTERN, text):
        if not regex.search(r"\p{Script=Khmer}", run):
            tokens.append(run)
            continue
        syllables = regex.findall(SYLLABLE_PATTERN, run)
        for size in range(minimum, maximum + 1):
            tokens.extend("".join(syllables[start:start + size])
                          for start in range(len(syllables) - size + 1))
    return tokens


class Analyzer:
    """Apply identical ordered text processing to articles and search queries."""

    def __init__(
        self,
        tokenizer: str = "khmercut",
        include_context: bool = True,
        stopword_path: Path = DEFAULT_STOPWORDS,
        syllable_ngram_min: int = 1,
        syllable_ngram_max: int = 2,
    ) -> None:
        if tokenizer not in TOKENIZERS:
            raise ValueError(f"Unknown tokenizer: {tokenizer}")
        if not 1 <= syllable_ngram_min <= syllable_ngram_max:
            raise ValueError("Syllable n-gram sizes must satisfy 1 <= minimum <= maximum")
        self.tokenizer = tokenizer
        self.include_context = include_context
        self.syllable_ngram_min = syllable_ngram_min
        self.syllable_ngram_max = syllable_ngram_max
        self.stopwords = read_stopwords(Path(stopword_path))
        self._backend = None
        if tokenizer == "khmercut":
            self._backend = import_module("khmercut").tokenize
        elif tokenizer == "khmernltk":
            word_tokenize = import_module("khmernltk").word_tokenize
            self._backend = partial(word_tokenize, return_tokens=True)

    def document_text(self, article: Mapping[str, Any]) -> str:
        """Put the article's context in front of its text before analysis."""
        text = article["text"]
        if not isinstance(text, str):
            raise TypeError("Article text must be a string")
        prefix = context_text(article) if self.include_context else ""
        return f"{prefix}\n{text}" if prefix else text

    def prepare(self, text: str) -> str:
        """Normalize, fold digits, lowercase, then remove punctuation."""
        normalized = normalize_khmer(text)
        for misspelling, canonical in SPELLING_MAP.items():
            normalized = normalized.replace(misspelling, canonical)
        return strip_punctuation(fold_digits(normalized).lower())

    def segment(self, text: str) -> list[str]:
        """Split prepared text into words; non-Khmer runs stay whole."""
        if self.tokenizer == "syllable_ngrams":
            return syllable_ngrams(text, self.syllable_ngram_min, self.syllable_ngram_max)
        tokens: list[str] = []
        backend = self._backend
        if backend is None:
            raise RuntimeError("Tokenizer backend is not initialized")
        for run in regex.findall(SCRIPT_RUN_PATTERN, text):
            if regex.search(r"\p{Script=Khmer}", run):
                tokens.extend(token for token in backend(run) if token.strip())
            else:
                tokens.append(run)
        return tokens

    def remove_stopwords(self, tokens: Sequence[str]) -> list[str]:
        return [token for token in tokens if token not in self.stopwords]

    def analyze(self, text: str) -> list[str]:
        """Return the final tokens for a query or a document."""
        return self.remove_stopwords(self.segment(self.prepare(text)))

    def analyze_document(self, article: Mapping[str, Any]) -> list[str]:
        return self.analyze(self.document_text(article))

    def config(self) -> dict[str, Any]:
        """Describe every setting that changes tokens, including code and package versions."""
        packages = ["regex"]
        if self.tokenizer == "khmercut":
            packages += ["khmercut", "python-crfsuite"]
        elif self.tokenizer == "khmernltk":
            packages += ["khmer-nltk", "sklearn-crfsuite", "python-crfsuite", "scikit-learn"]
        code = Path(__file__).read_bytes() + Path(normalization.__file__).read_bytes()
        return {
            "tokenizer": self.tokenizer,
            "include_context": self.include_context,
            "context_fields": list(CONTEXT_FIELDS),
            "syllable_ngram_min": self.syllable_ngram_min,
            "syllable_ngram_max": self.syllable_ngram_max,
            "stopwords": sorted(self.stopwords),
            "unicode_database_version": unicodedata.unidata_version,
            "package_versions": {package: version(package) for package in packages},
            "code_sha256": _normalized_code_sha256(code),
        }

    def assert_compatible(self, saved: Mapping[str, Any]) -> None:
        """Refuse an index that was built with different settings."""
        current = self.config()
        differences = sorted(key for key in saved.keys() | current.keys()
                             if saved.get(key) != current.get(key))
        if differences:
            raise ValueError(f"Analyzer settings differ from the index ({', '.join(differences)}). "
                             "Rebuild the BM25 index.")

    @classmethod
    def from_config(cls, saved: Mapping[str, Any]) -> "Analyzer":
        """Recreate the analyzer that built an index, then check nothing else changed."""
        analyzer = cls(
            tokenizer=saved["tokenizer"],
            include_context=saved["include_context"],
            syllable_ngram_min=saved["syllable_ngram_min"],
            syllable_ngram_max=saved["syllable_ngram_max"],
        )
        analyzer.assert_compatible(saved)
        return analyzer
