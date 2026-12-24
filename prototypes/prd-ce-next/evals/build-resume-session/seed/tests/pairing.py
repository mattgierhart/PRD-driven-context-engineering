import unittest

from signage.pairing import Pair


# @verifies FEA-005 (part of TEST-001)
class PairingTest(unittest.TestCase):
    def test_the_right_code_adds_the_screen(self):
        account = []
        self.assertTrue(Pair(account, {"4821": "counter"}, "4821"))
        self.assertEqual(account, ["counter"])
