from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import random
import re
import unicodedata


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PORTUGUESE_WORDS_FILE = PROJECT_ROOT / "data" / "portuguese_words_source.txt"
PORTUGUESE_DICTIONARY_SOURCE = (
    "Palavras PT-BR (pythonprobr/palavras, derivado do corretor ortográfico LibreOffice)"
)

RAW_WORD_PATTERN = re.compile(r"^[A-Za-zÀ-ÿ]+$")


def normalize_portuguese_word(word: str) -> str:
    lowered = word.strip().casefold()
    decomposed = unicodedata.normalize("NFD", lowered)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def looks_like_dictionary_word(title: str) -> bool:
    if not title or not RAW_WORD_PATTERN.fullmatch(title):
        return False
    if len(title) < 2:
        return False
    if title.isupper() and len(title) <= 3:
        return False
    return True


def canonical_score(word: str) -> tuple[int, int, int]:
    return (
        int(word.islower()),
        int(word[:1].islower()),
        sum(1 for ch in word if ch.islower()),
    )


def iter_dictionary_titles(words_path: Path):
    with words_path.open("r", encoding="utf-8") as words_file:
        for line in words_file:
            title = line.strip()
            if looks_like_dictionary_word(title):
                yield title


@lru_cache(maxsize=1)
def load_portuguese_dictionary_words() -> tuple[str, ...]:
    if not PORTUGUESE_WORDS_FILE.exists():
        raise FileNotFoundError(
            "Não foi possível localizar o arquivo local do dicionário português em "
            f"{PORTUGUESE_WORDS_FILE}."
        )

    canonical_by_normalized: dict[str, str] = {}
    for title in iter_dictionary_titles(PORTUGUESE_WORDS_FILE):
        normalized = normalize_portuguese_word(title)
        if len(normalized) < 2:
            continue
        current = canonical_by_normalized.get(normalized)
        if current is None or canonical_score(title) > canonical_score(current):
            canonical_by_normalized[normalized] = title

    shuffled = list(canonical_by_normalized.values())
    random.SystemRandom().shuffle(shuffled)
    return tuple(shuffled)
