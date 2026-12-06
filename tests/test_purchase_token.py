"""Offline regression: retired private-database token reader and checkout CLI."""
import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("retired_purchase_token_checks", ROOT / "ultra0.py")
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)


class RetiredCheckoutTests(unittest.TestCase):
    def test_private_database_reader_is_removed(self):
        self.assertFalse(hasattr(script, "read_purchase_token"))

    def test_retired_checkout_rejected_before_adb(self):
        for plan in ("pro12", "pro6", "pro6b", "pro6c", "auto"):
            with self.subTest(plan=plan), patch.object(
                sys, "argv", ["ultra0.py", "--account", "fixture@example.test", "--plan", plan]
            ), patch.object(script, "find_adb") as adb, contextlib.redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(SystemExit) as exc:
                    script.main()
                self.assertEqual(exc.exception.code, 2)
                self.assertTrue("Legacy checkout has been retired" in errors.getvalue() or "invalid choice" in errors.getvalue())
                adb.assert_not_called()


if __name__ == "__main__":
    unittest.main()
