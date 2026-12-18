"""Text preprocessing shared by dense embedding and query search."""

import re
import unicodedata

from ..tokenization import khmer_word_tokens


def normalize_text(value: object) -> str:
    """Normalize Unicode and whitespace for dense model inputs."""
    text = unicodedata.normalize("NFC", str(value or ""))
    text = re.sub(r"[\u200b-\u200f\u2060\ufeff]", "", text)
    text = re.sub(r"[ \t\f\v]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def normalize_unicode(text, settings):
    text = unicodedata.normalize("NFC", text)
    return re.sub(r"[\u200b-\u200f\u2060\ufeff]", "", text)


def normalize_whitespace(text, settings):
    return " ".join(text.split())


def remove_selected_punctuation(text, settings):
    return text.translate(str.maketrans({char: " " for char in settings["punctuation"]}))


def remove_stopwords(text, settings):
    protected = {"មិន", "គ្មាន", "ពុំ", "កុំ", "លើកលែង", "មាត្រា"}
    stopwords = set(settings.get("stopwords", [])) - protected
    return " ".join(
        word for word in khmer_word_tokens(text)
        if word not in stopwords or re.search(r"[0-9០-៩]", word)
    )


# Add new methods here so indexing and online queries use the same functions.
CLEANING_METHODS = {
    "normalize_unicode": normalize_unicode,
    "normalize_whitespace": normalize_whitespace,
    "remove_selected_punctuation": remove_selected_punctuation,
    "remove_stopwords": remove_stopwords,
}


def clean_search_text(text, settings):
    for name in settings.get("steps", []):
        if name not in CLEANING_METHODS:
            raise ValueError(f"Unknown search cleaning method: {name}")
        text = CLEANING_METHODS[name](text, settings)
    return text.strip()
