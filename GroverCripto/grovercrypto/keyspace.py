from __future__ import annotations

from dataclasses import dataclass
import math

from .portuguese_dictionary import (
    PORTUGUESE_DICTIONARY_SOURCE,
    load_portuguese_dictionary_words,
    normalize_portuguese_word,
)


KEY_WORDS = list(load_portuguese_dictionary_words())
DICTIONARY_SOURCE = PORTUGUESE_DICTIONARY_SOURCE

WORD_TO_KEY = {word: index for index, word in enumerate(KEY_WORDS)}
NORMALIZED_TO_CANONICAL = {
    normalize_portuguese_word(word): word for word in KEY_WORDS
}
KEYSPACE_SIZE = len(KEY_WORDS)
KEYSPACE_BITS = math.ceil(math.log2(KEYSPACE_SIZE))


@dataclass(frozen=True)
class KeyInfo:
    value: int
    bits: str
    word: str


def format_key_bits(value: int) -> str:
    return format(value, f"0{KEYSPACE_BITS}b")


def keyword_to_keyinfo(keyword: str) -> KeyInfo:
    normalized = normalize_portuguese_word(keyword)
    canonical = NORMALIZED_TO_CANONICAL.get(normalized)
    if canonical is None:
        raise ValueError(
            "A palavra digitada não foi encontrada no dicionário da língua portuguesa "
            f"empacotado na aplicação ({DICTIONARY_SOURCE})."
        )

    value = WORD_TO_KEY[canonical]
    return KeyInfo(value=value, bits=format_key_bits(value), word=canonical)


def keyinfo_from_value(value: int) -> KeyInfo:
    normalized_value = int(value)
    if normalized_value < 0:
        raise ValueError("O valor da chave não pode ser negativo.")

    if normalized_value >= KEYSPACE_SIZE:
        return KeyInfo(
            value=normalized_value,
            bits=format_key_bits(normalized_value),
            word="estado_auxiliar",
        )

    return KeyInfo(
        value=normalized_value,
        bits=format_key_bits(normalized_value),
        word=KEY_WORDS[normalized_value],
    )
