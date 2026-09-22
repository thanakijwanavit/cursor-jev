import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["JEV_STATE_DIR"] = str(Path(__file__).resolve().parent / ".state")

import unittest

import server


class RouterTests(unittest.TestCase):
    def test_short_reply(self):
        self.assertTrue(server.is_short_reply("yes do that but make it shorter"))
        self.assertTrue(server.is_short_reply("ok"))
        self.assertFalse(server.is_short_reply("Rename the variable addr to vault_addr in server.py"))

    def test_cost(self):
        self.assertEqual(server._cost({"input_tokens": 1_000_000}), 0.042)
        self.assertLess(server._cost({"input_tokens": 499}), 0.0001)

    def test_unsure_flag(self):
        self.assertTrue(server._unsure({"size": {"type": "choice", "confidence": 0.59}}))
        self.assertFalse(server._unsure({"size": {"type": "choice", "confidence": 0.97}}))
        self.assertTrue(server._unsure({"today": {"type": "noul", "noul": 0.5}}))


if __name__ == "__main__":
    unittest.main()
