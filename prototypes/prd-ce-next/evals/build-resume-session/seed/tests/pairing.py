import unittest

from signage.pairing import Pair, WRONG_CODE


# @verifies FEA-005 (part of TEST-001, and TEST-007)
class PairingTest(unittest.TestCase):
    def test_the_right_code_adds_the_screen(self):
        account = []
        self.assertTrue(Pair(account, {"4821": "counter"}, "4821"))
        self.assertEqual(account, ["counter"])

    def test_a_wrong_code_adds_nothing(self):
        account = []
        self.assertFalse(Pair(account, {"4821": "counter"}, "4812"))
        self.assertEqual(account, [])
        self.assertEqual(WRONG_CODE, "No screen shows that code")
