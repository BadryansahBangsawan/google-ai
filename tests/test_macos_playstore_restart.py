"""macOS MuMu regression: do not force-stop Play Store before an account read."""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import call, patch

script = Path(__file__).resolve().parents[1] / "ultra0.py"
spec = importlib.util.spec_from_file_location("mac_playstore_restart", script)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class MacPlayStoreRestartTests(unittest.TestCase):
    def test_darwin_account_read_dismisses_sheet_instead_of_force_stopping(self):
        launcher = f"{mod.VENDING}/.LauncherAlias"
        with (
            patch.object(mod.sys, "platform", "darwin"),
            patch.object(mod, "sh", side_effect=["", launcher, ""]) as adb,
            patch.object(mod.time, "sleep"),
            patch.object(mod, "nodes", return_value=[
                {"desc": "Google Account: selected@example.test"}]),
        ):
            def capture():
                commands = [invocation.args[1] for invocation in adb.call_args_list]
                self.assertIn("input keyevent 4", commands)
                self.assertFalse(any("am force-stop" in command for command in commands))
                self.assertEqual(
                    adb.call_args_list[-1],
                    call("shell", f"am start -n {launcher}", timeout=25),
                )
                return f'<node package="{mod.VENDING}"/>'

            with patch.object(mod, "ui_xml", side_effect=capture):
                self.assertEqual(
                    mod.current_play_account(restart=True),
                    "selected@example.test",
                )
