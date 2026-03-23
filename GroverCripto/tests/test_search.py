import unittest

from grovercrypto.keyspace import KEYSPACE_BITS, KEYSPACE_SIZE, keyword_to_keyinfo
from grovercrypto.search import grover_search, linear_search, optimal_grover_iterations


class SearchAlgorithmsTestCase(unittest.TestCase):
    def test_linear_search_finds_matching_word(self):
        phrase = "linha do tempo"
        secret = keyword_to_keyinfo("fogo")

        result = linear_search(phrase, secret.value)

        self.assertTrue(result.found)
        self.assertEqual(result.found_value, secret.value)
        self.assertEqual(result.steps_to_match, secret.value + 1)
        self.assertTrue(any(entry.get("summary") for entry in result.trace))

    def test_grover_search_amplifies_target_state(self):
        secret = keyword_to_keyinfo("ponte")

        result = grover_search(secret.value)

        self.assertTrue(result.found)
        self.assertEqual(result.found_value, secret.value)
        self.assertEqual(result.iterations, optimal_grover_iterations(KEYSPACE_SIZE))
        self.assertGreater(result.target_probability, 0.9)
        self.assertEqual(len(result.distribution[0]["state"]), KEYSPACE_BITS)
        self.assertGreater(KEYSPACE_SIZE, 10000)


if __name__ == "__main__":
    unittest.main()
