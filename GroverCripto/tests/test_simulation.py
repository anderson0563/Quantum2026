import unittest

from grovercrypto.simulation import run_demonstration


class DemonstrationTestCase(unittest.TestCase):
    def test_demonstration_returns_consistent_payload(self):
        payload = run_demonstration("A chave esta escondida", "pedra")

        self.assertEqual(payload["secret"]["word"], "pedra")
        self.assertEqual(payload["linear"]["found_word"], "pedra")
        self.assertEqual(payload["grover"]["found_word"], "pedra")
        self.assertTrue(payload["verification"]["phrase_matches"])
        self.assertTrue(payload["comparison"]["quadratic_gain_confirmed"])


if __name__ == "__main__":
    unittest.main()
