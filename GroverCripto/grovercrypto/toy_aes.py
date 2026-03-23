from __future__ import annotations

from typing import Iterable


SBOX = [0x9, 0x4, 0xA, 0xB, 0xD, 0x1, 0x8, 0x5, 0x6, 0x2, 0x0, 0x3, 0xC, 0xE, 0xF, 0x7]
INV_SBOX = [0] * 16
for nibble, substituted in enumerate(SBOX):
    INV_SBOX[substituted] = nibble

BLOCK_SIZE_BYTES = 2


def gf4_multiply(left: int, right: int) -> int:
    result = 0
    a = left & 0xF
    b = right & 0xF

    for _ in range(4):
        if b & 1:
            result ^= a
        carry = a & 0x8
        a = (a << 1) & 0xF
        if carry:
            a ^= 0x3
        b >>= 1

    return result & 0xF


def rotate_nibble(byte_value: int) -> int:
    return ((byte_value & 0xF) << 4) | ((byte_value >> 4) & 0xF)


def rotate_word(value: int, shift: int) -> int:
    normalized_shift = shift % 16
    return ((value << normalized_shift) | (value >> (16 - normalized_shift))) & 0xFFFF


def sub_byte(byte_value: int) -> int:
    high = SBOX[(byte_value >> 4) & 0xF]
    low = SBOX[byte_value & 0xF]
    return (high << 4) | low


def g_function(byte_value: int, round_constant: int) -> int:
    return sub_byte(rotate_nibble(byte_value)) ^ round_constant


def expand_round_keys(master_key_value: int) -> list[int]:
    lower = master_key_value & 0xFFFF
    upper = (master_key_value >> 16) & 0xFFFF

    round_key0 = lower
    round_key1 = rotate_word(lower, 3) ^ upper ^ 0xA55A
    round_key2 = rotate_word(lower, 7) ^ ((upper * 0x0101) & 0xFFFF) ^ 0x3CC3

    word0 = (round_key0 >> 8) & 0xFF
    word1 = round_key0 & 0xFF
    word2 = ((round_key1 >> 8) & 0xFF) ^ g_function(word1, 0x80)
    word3 = (round_key1 & 0xFF) ^ word2 ^ word1
    word4 = ((round_key2 >> 8) & 0xFF) ^ g_function(word3, 0x30)
    word5 = (round_key2 & 0xFF) ^ word4 ^ word3
    return [
        (word0 << 8) | word1,
        (word2 << 8) | word3,
        (word4 << 8) | word5,
    ]


def int_to_state(value: int) -> list[int]:
    return [
        (value >> 12) & 0xF,
        (value >> 8) & 0xF,
        (value >> 4) & 0xF,
        value & 0xF,
    ]


def state_to_int(state: Iterable[int]) -> int:
    nibbles = list(state)
    return (
        ((nibbles[0] & 0xF) << 12)
        | ((nibbles[1] & 0xF) << 8)
        | ((nibbles[2] & 0xF) << 4)
        | (nibbles[3] & 0xF)
    )


def bytes_to_state(block: bytes) -> list[int]:
    if len(block) != BLOCK_SIZE_BYTES:
        raise ValueError("Cada bloco deve possuir exatamente 2 bytes.")
    return int_to_state((block[0] << 8) | block[1])


def state_to_bytes(state: Iterable[int]) -> bytes:
    value = state_to_int(state)
    return bytes([(value >> 8) & 0xFF, value & 0xFF])


def add_round_key(state: Iterable[int], round_key: int) -> list[int]:
    state_value = state_to_int(state)
    return int_to_state(state_value ^ round_key)


def sub_nibbles(state: Iterable[int]) -> list[int]:
    return [SBOX[nibble & 0xF] for nibble in state]


def inverse_sub_nibbles(state: Iterable[int]) -> list[int]:
    return [INV_SBOX[nibble & 0xF] for nibble in state]


def shift_rows(state: Iterable[int]) -> list[int]:
    s0, s1, s2, s3 = list(state)
    return [s0, s1, s3, s2]


def mix_columns(state: Iterable[int]) -> list[int]:
    s0, s1, s2, s3 = list(state)
    return [
        s0 ^ gf4_multiply(4, s2),
        s1 ^ gf4_multiply(4, s3),
        gf4_multiply(4, s0) ^ s2,
        gf4_multiply(4, s1) ^ s3,
    ]


def inverse_mix_columns(state: Iterable[int]) -> list[int]:
    s0, s1, s2, s3 = list(state)
    return [
        gf4_multiply(9, s0) ^ gf4_multiply(2, s2),
        gf4_multiply(9, s1) ^ gf4_multiply(2, s3),
        gf4_multiply(2, s0) ^ gf4_multiply(9, s2),
        gf4_multiply(2, s1) ^ gf4_multiply(9, s3),
    ]


def encrypt_block(block: bytes, master_key_value: int) -> bytes:
    round_key0, round_key1, round_key2 = expand_round_keys(master_key_value)
    state = bytes_to_state(block)
    state = add_round_key(state, round_key0)
    state = sub_nibbles(state)
    state = shift_rows(state)
    state = mix_columns(state)
    state = add_round_key(state, round_key1)
    state = sub_nibbles(state)
    state = shift_rows(state)
    state = add_round_key(state, round_key2)
    return state_to_bytes(state)


def decrypt_block(block: bytes, master_key_value: int) -> bytes:
    round_key0, round_key1, round_key2 = expand_round_keys(master_key_value)
    state = bytes_to_state(block)
    state = add_round_key(state, round_key2)
    state = shift_rows(state)
    state = inverse_sub_nibbles(state)
    state = add_round_key(state, round_key1)
    state = inverse_mix_columns(state)
    state = shift_rows(state)
    state = inverse_sub_nibbles(state)
    state = add_round_key(state, round_key0)
    return state_to_bytes(state)


def pad_bytes(data: bytes) -> bytes:
    padding_length = BLOCK_SIZE_BYTES - (len(data) % BLOCK_SIZE_BYTES)
    if padding_length == 0:
        padding_length = BLOCK_SIZE_BYTES
    return data + bytes([padding_length] * padding_length)


def unpad_bytes(data: bytes) -> bytes:
    if not data:
        raise ValueError("Nao ha dados suficientes para remover padding.")
    padding_length = data[-1]
    if padding_length < 1 or padding_length > BLOCK_SIZE_BYTES:
        raise ValueError("Padding invalido para a cifra AES educacional.")
    if data[-padding_length:] != bytes([padding_length] * padding_length):
        raise ValueError("Padding inconsistente para a cifra AES educacional.")
    return data[:-padding_length]


def encrypt_text(plaintext: str, master_key_value: int) -> str:
    encoded = pad_bytes(plaintext.encode("utf-8"))
    encrypted = bytearray()
    for index in range(0, len(encoded), BLOCK_SIZE_BYTES):
        encrypted.extend(encrypt_block(encoded[index : index + BLOCK_SIZE_BYTES], master_key_value))
    return encrypted.hex().upper()


def decrypt_text(ciphertext_hex: str, master_key_value: int) -> str:
    raw = bytes.fromhex(ciphertext_hex)
    if len(raw) % BLOCK_SIZE_BYTES != 0:
        raise ValueError("O ciphertext deve ser multiplo de 2 bytes.")

    decrypted = bytearray()
    for index in range(0, len(raw), BLOCK_SIZE_BYTES):
        decrypted.extend(decrypt_block(raw[index : index + BLOCK_SIZE_BYTES], master_key_value))
    return unpad_bytes(bytes(decrypted)).decode("utf-8")
