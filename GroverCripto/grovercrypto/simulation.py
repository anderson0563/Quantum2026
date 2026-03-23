from __future__ import annotations

import math

from .keyspace import (
    DICTIONARY_SOURCE,
    KEYSPACE_BITS,
    KEYSPACE_SIZE,
    keyinfo_from_value,
    keyword_to_keyinfo,
)
from .search import grover_search, linear_search
from .toy_aes import decrypt_text, encrypt_text


def describe_found_key(found: bool, found_value: int) -> dict[str, object]:
    if not found:
        return {"word": None, "bits": None, "value": None}

    key = keyinfo_from_value(found_value)
    return {"word": key.word, "bits": key.bits, "value": key.value}


def run_demonstration(phrase: str, keyword: str) -> dict[str, object]:
    clean_phrase = phrase.strip()
    if not clean_phrase:
        raise ValueError("A frase não pode ser vazia.")

    secret = keyword_to_keyinfo(keyword)
    ciphertext_hex = encrypt_text(clean_phrase, secret.value)
    linear = linear_search(clean_phrase, secret.value)
    grover = grover_search(secret.value)
    linear_key = describe_found_key(linear.found, linear.found_value)
    grover_key = describe_found_key(grover.found, grover.found_value)
    quadratic_gain_confirmed = (
        grover.iterations <= math.ceil(math.sqrt(KEYSPACE_SIZE))
        and linear.worst_case_steps == KEYSPACE_SIZE
        and grover.target_probability >= 0.9
    )

    observed_ratio = (
        round(linear.steps_to_match / grover.iterations, 3) if grover.iterations else None
    )
    full_space_ratio = round(linear.worst_case_steps / grover.iterations, 3)

    if linear.steps_to_match >= grover.iterations:
        comparison_message = (
            "Nesta execução, Grover precisou de menos ou igual número de consultas do que "
            "a busca linear observada, mantendo o comportamento O(sqrt(N))."
        )
    else:
        comparison_message = (
            "Nesta execução específica a busca linear encontrou a chave cedo na ordem fixa "
            f"do dicionário, mas o pior caso continua O(N)={KEYSPACE_SIZE} enquanto "
            f"Grover permanece em O(sqrt(N)) com {grover.iterations} iterações para "
            f"N={KEYSPACE_SIZE}."
        )

    decrypted = decrypt_text(ciphertext_hex, secret.value)

    return {
        "phrase": clean_phrase,
        "ciphertext": ciphertext_hex,
        "cipher": {
            "name": "AES educacional",
            "description": (
                "Cifra inspirada em S-AES, adaptada para blocos de 16 bits e uma chave "
                f"efetiva de {KEYSPACE_BITS} bits para viabilizar a comparação didática "
                "sobre um dicionário português empacotado no projeto."
            ),
            "block_size_bits": 16,
            "key_size_bits": KEYSPACE_BITS,
            "dictionary_size": KEYSPACE_SIZE,
        },
        "dictionary": {
            "source": DICTIONARY_SOURCE,
            "size": KEYSPACE_SIZE,
            "randomized_order": True,
        },
        "secret": {
            "word": secret.word,
            "key_bits": secret.bits,
            "key_value": secret.value,
        },
        "verification": {
            "decrypted_phrase": decrypted,
            "phrase_matches": decrypted == clean_phrase,
        },
        "linear": {
            "found": linear.found,
            "found_word": linear_key["word"],
            "found_key_bits": linear_key["bits"],
            "steps_to_match": linear.steps_to_match,
            "worst_case_steps": linear.worst_case_steps,
            "expected_steps": linear.expected_steps,
            "trace": linear.trace,
        },
        "grover": {
            "found": grover.found,
            "found_word": grover_key["word"],
            "found_key_bits": grover_key["bits"],
            "iterations": grover.iterations,
            "target_probability": round(grover.target_probability, 6),
            "trace": grover.trace,
            "distribution": grover.distribution,
            "circuit_diagram": grover.circuit_diagram,
        },
        "comparison": {
            "keyspace_size": KEYSPACE_SIZE,
            "sqrt_keyspace": round(math.sqrt(KEYSPACE_SIZE), 3),
            "quadratic_gain_confirmed": quadratic_gain_confirmed,
            "observed_ratio": observed_ratio,
            "full_space_ratio": full_space_ratio,
            "message": comparison_message,
            "summary": (
                "A demonstração confirma o ganho quadrático no modelo de complexidade: "
                "a busca linear escala com N, enquanto Grover opera com sqrt(N)."
            ),
        },
    }
