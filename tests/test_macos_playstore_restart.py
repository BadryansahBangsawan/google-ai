"""Offline regression tests for safe macOS Play Store refresh."""
import importlib.util
import subprocess
import unittest
from pathlib import Path
from unittest.mock import call, patch

script = Path(__file__).resolve().parents[1] / "ultra0.py"
spec = importlib.util.spec_from_file_location("mac_playstore_restart", script)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

PLAY = mod.VENDING
ACCOUNT_DIALOG = (
    f'<hierarchy><node package="{PLAY}" class="android.app.Dialog">'
    f'<node package="{PLAY}" content-desc="Close account menu" '
    'enabled="true" clickable="true"/></node></hierarchy>'
)
PLAY_HOME = f'<hierarchy><node package="{PLAY}" class="android.widget.FrameLayout"/></hierarchy>'
OTHER_APP = '<hierarchy><node package="com.android.settings"/></hierarchy>'
PAYMENT_DIALOG = (
    f'<hierarchy><node package="{PLAY}" class="android.app.Dialog">'
    f'<node package="{PLAY}" content-desc="Confirm purchase"/></node></hierarchy>'
)


class MacPlayStoreRestartTests(unittest.TestCase):
    def test_explicit_account_dialog_can_be_dismissed(self):
        with patch.object(mod, "_capture_ui_once", return_value=ACCOUNT_DIALOG), \
             patch.object(mod, "sh") as adb:
            self.assertTrue(mod.dismiss_play_account_dialog_on_mac())
        adb.assert_called_once_with("shell", "input keyevent 4", timeout=10)

    def test_unknown_or_unrelated_ui_never_receives_back(self):
        for xml in (PLAY_HOME, OTHER_APP, PAYMENT_DIALOG, "",
                    ACCOUNT_DIALOG.replace('enabled="true"', 'enabled="false"'),
                    ACCOUNT_DIALOG.replace("</hierarchy>",
                                           '<node package="com.android.settings"/></hierarchy>')):
            with self.subTest(xml=xml), \
                 patch.object(mod, "_capture_ui_once", return_value=xml), \
                 patch.object(mod, "sh") as adb:
                self.assertFalse(mod.dismiss_play_account_dialog_on_mac())
                adb.assert_not_called()

    def test_capture_failure_never_receives_back(self):
        for error in (mod.UICaptureError("failed"), OSError("unavailable"),
                      subprocess.TimeoutExpired("uiautomator", 20)):
            with self.subTest(error=type(error).__name__), \
                 patch.object(mod, "_capture_ui_once", side_effect=error), \
                 patch.object(mod, "sh") as adb:
                self.assertFalse(mod.dismiss_play_account_dialog_on_mac())
                adb.assert_not_called()

    def test_darwin_account_read_refreshes_without_blind_back(self):
        launcher = f"{PLAY}/.LauncherAlias"
        for initial, back in ((ACCOUNT_DIALOG, True), (PLAY_HOME, False),
                              (OTHER_APP, False), ("", False)):
            with self.subTest(back=back, initial=initial), \
                 patch.object(mod.sys, "platform", "darwin"), \
                 patch.object(mod, "_capture_ui_once", return_value=initial), \
                 patch.object(mod, "sh", side_effect=([""] if back else []) + [launcher, ""]) as adb, \
                 patch.object(mod.time, "sleep"), \
                 patch.object(mod, "ui_xml", return_value=PLAY_HOME) as capture, \
                 patch.object(mod, "nodes", return_value=[
                     {"desc": "Google Account: selected@example.test"}]):
                self.assertEqual(mod.current_play_account(restart=True), "selected@example.test")
                capture.assert_called_once_with()
            commands = [invocation.args[1] for invocation in adb.call_args_list]
            self.assertEqual("input keyevent 4" in commands, back)
            self.assertFalse(any("force-stop" in cmd for cmd in commands))
            self.assertEqual(adb.call_args_list[-1],
                             call("shell", f"am start -n {launcher}", timeout=25))

    def test_darwin_offer_refresh_without_blind_back(self):
        for initial, back in ((ACCOUNT_DIALOG, True), (PLAY_HOME, False),
                              (OTHER_APP, False), ("", False)):
            with self.subTest(initial=initial), \
                 patch.object(mod.sys, "platform", "darwin"), \
                 patch.object(mod, "_capture_ui_once", return_value=initial), \
                 patch.object(mod, "sh", side_effect=["4321"] + ([""] if back else []) + ["", "4321"]) as adb, \
                 patch.object(mod.time, "sleep"):
                self.assertTrue(mod.ensure_vending(retry_startup=True, restart=True))
            commands = [invocation.args[1] for invocation in adb.call_args_list]
            self.assertEqual("input keyevent 4" in commands, back)
            self.assertFalse(any("force-stop" in cmd for cmd in commands))

    def test_darwin_startup_retry_remains_bounded_without_force_stop(self):
        with patch.object(mod.sys, "platform", "darwin"), \
             patch.object(mod, "sh", return_value="") as adb, \
             patch.object(mod.time, "sleep"), \
             patch.object(mod, "_capture_ui_once") as capture:
            self.assertFalse(mod.ensure_vending(retry_startup=True, restart=True))
        commands = [invocation.args[1] for invocation in adb.call_args_list]
        self.assertEqual(sum(cmd.startswith("monkey ") for cmd in commands), 2)
        self.assertFalse(any("force-stop" in cmd or "keyevent" in cmd for cmd in commands))
        capture.assert_not_called()
