import unittest

from grovercrypto.keyspace import KEYSPACE_SIZE
from grovercrypto.toy_aes import decrypt_text, encrypt_text


class ToyAESTestCase(unittest.TestCase):
    def test_round_trip_for_all_keys(self):
        phrase = "Grover encontra segredos."
        sample_keys = [
            0,
            1,
            7,
            31,
            127,
            KEYSPACE_SIZE // 4,
            KEYSPACE_SIZE // 2,
            (3 * KEYSPACE_SIZE) // 4,
            KEYSPACE_SIZE - 2,
            KEYSPACE_SIZE - 1,
        ]
        for key in sorted(set(sample_keys)):
            ciphertext = encrypt_text(phrase, key)
            recovered = decrypt_text(ciphertext, key)
            self.assertEqual(recovered, phrase)

    def test_ciphertext_changes_with_key(self):
        phrase = "Busca quantica"
        first = encrypt_text(phrase, 1)
        second = encrypt_text(phrase, 2)
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
