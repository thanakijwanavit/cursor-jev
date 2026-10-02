import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["JEV_STATE_DIR"] = str(Path(__file__).resolve().parent / ".state")

import subprocess
import tempfile
import unittest
from unittest import mock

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


class KeyTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.file = Path(self.dir.name) / "api-key"
        for patch in (
            mock.patch.object(server, "KEY_FILE", self.file),
            mock.patch.dict(os.environ, {}, clear=False),
            mock.patch.object(server, "_keychain", side_effect=subprocess.CalledProcessError(44, "security")),
            mock.patch.object(server.urllib.request, "urlopen", side_effect=AssertionError("Vault was asked")),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        os.environ.pop("TYPESAFE_API_KEY", None)

    def write(self, text, mode):
        self.file.write_text(text)
        self.file.chmod(mode)

    def test_key_file_is_used_before_vault(self):
        self.write("file-key\n", 0o600)
        self.assertEqual(server._api_key(), "file-key")
        server._keychain.assert_not_called()

    def test_environment_wins_over_the_file(self):
        self.write("file-key\n", 0o600)
        os.environ["TYPESAFE_API_KEY"] = " env-key "
        self.assertEqual(server._api_key(), "env-key")

    def test_a_file_others_can_read_is_ignored(self):
        for mode in (0o644, 0o640, 0o604):
            self.write("file-key\n", mode)
            self.assertEqual(server._key_file(), "")
        with self.assertRaises(RuntimeError) as raised:
            server._api_key()
        self.assertNotIn("file-key", str(raised.exception))

    def test_missing_empty_or_unreadable_file_falls_through(self):
        self.assertEqual(server._key_file(), "")
        self.write("  \n", 0o600)
        self.assertEqual(server._key_file(), "")
        self.file.write_bytes(b"\xff\xfe\x00")
        self.assertEqual(server._key_file(), "")
        with mock.patch.object(server, "VAULT_ADDR", ""), self.assertRaises(RuntimeError) as raised:
            server._api_key()
        self.assertIn("mode 600", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
