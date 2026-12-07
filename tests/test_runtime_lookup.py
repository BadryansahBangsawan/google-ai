"""Regression tests for safe cross-codepage runtime lookup on Windows."""
import base64
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("runtime_lookup", ROOT / "scripts" / "runtime-lookup.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class RuntimeLookupTests(unittest.TestCase):
    def test_active_play_profile_uses_one_proven_android_device(self):
        import ultra0

        aliases = ["127.0.0.1:16384", "emulator-5554"]
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=aliases), \
             patch("device_selector.boot_uuid", return_value="single-device") as boot, \
             patch("device_selector.adb_command", return_value=subprocess.CompletedProcess(
                 [], 0, "eplus-adb-check\n", "")) as probe, \
             patch.object(ultra0, "ADB"), patch.object(ultra0, "SERIAL"), \
             patch.object(ultra0, "current_play_account", return_value="profile@example.test") as profile, \
             patch.object(ultra0, "available_google_accounts") as candidates:
            self.assertEqual(json.loads(module.resolve_value("active-play-profile")), {
                "status": "ready", "account": "profile@example.test", "serial": "emulator-5554",
            })
            self.assertEqual(ultra0.SERIAL, "emulator-5554")
            profile.assert_called_once_with(restart=True)
            probe.assert_called_once_with(
                "adb", "-s", "emulator-5554", "shell", "echo", "eplus-adb-check", timeout=6)
            profile.reset_mock()
            probe.reset_mock()
            boot.side_effect = ("first", "second")
            self.assertEqual(json.loads(module.resolve_value("active-play-profile")), {"status": "device_ambiguous"})
            profile.assert_not_called()
            probe.assert_not_called()
            candidates.assert_not_called()

    def test_selected_offline_transport_does_not_touch_another_device(self):
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=["emulator-5556"]), \
             patch("device_selector.close_blocking_apps") as close_apps, \
             patch("device_selector.adb_command") as adb, \
             patch("ultra0.current_play_account") as profile:
            self.assertEqual(json.loads(module.resolve_value(
                "active-play-profile", "emulator-5554", close_apps=True)), {"status": "device_mismatch"})
        close_apps.assert_not_called()
        adb.assert_not_called()
        profile.assert_not_called()

    def test_online_transport_without_shell_response_stops_before_profile_lookup(self):
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=["emulator-5554"]), \
             patch("device_selector.adb_command", return_value=None), \
             patch("ultra0.current_play_account") as profile:
            self.assertEqual(json.loads(module.resolve_value("active-play-profile")), {
                "status": "adb_shell_unresponsive",
            })
        profile.assert_not_called()

    def test_active_play_profile_returns_no_identity_after_failed_capture(self):
        import ultra0

        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=["emulator-5554"]), \
             patch("device_selector.adb_command", return_value=subprocess.CompletedProcess(
                 [], 0, "eplus-adb-check\n", "")), \
             patch.object(ultra0, "ADB"), patch.object(ultra0, "SERIAL"), \
             patch.object(ultra0, "current_play_account", side_effect=ultra0.UICaptureError):
            self.assertEqual(json.loads(module.resolve_value("active-play-profile")), {"status": "ui_capture_failed"})

    def test_account_settings_combines_proven_aliases_and_rejects_distinct_devices(self):
        aliases = ["127.0.0.1:16384", "emulator-5554"]
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=aliases), \
             patch("device_selector.boot_uuid", return_value="mock-boot") as boot, \
             patch("device_selector.adb_command", return_value=subprocess.CompletedProcess(
                 [], 0, "Status: ok\n", "")) as adb:
            self.assertEqual(module.resolve_value("android-account-settings-connected"), "opened")
            self.assertEqual(adb.call_args.args[1:3], ("-s", "emulator-5554"))
            adb.reset_mock()
            boot.side_effect = ("boot-one", "boot-two")
            self.assertEqual(module.resolve_value("android-account-settings-connected"), "multiple_devices")
            self.assertEqual(module.resolve_value("android-account-settings-connected", "offline"), "device_offline")
            adb.assert_not_called()

    def test_account_settings_opens_only_android_settings_on_explicit_device(self):
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=["emulator-5554", "emulator-5556"]), \
             patch("device_selector.adb_command", return_value=subprocess.CompletedProcess(
                 [], 0, "Starting: Intent\nStatus: ok\n", "")) as adb:
            self.assertEqual(module.resolve_value("android-account-settings", "emulator-5556"), "opened")
        adb.assert_called_once_with(
            "adb", "-s", "emulator-5556", "shell", "am", "start", "-W",
            "-a", "android.settings.SYNC_SETTINGS", "-p", "com.android.settings", timeout=20,
        )

    def test_account_settings_does_not_switch_to_another_device(self):
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=["emulator-5554"]), \
             patch("device_selector.adb_command") as adb:
            self.assertEqual(module.resolve_value("android-account-settings", "emulator-5556"), "device_offline")
        adb.assert_not_called()

    def test_account_settings_distinguishes_failed_adb_listing_from_offline(self):
        cases = (
            (None, "adb_error"),
            (subprocess.CompletedProcess([], 1, "", "ADB error"), "adb_error"),
            (subprocess.CompletedProcess([], 0, "List of devices attached\n", ""), "device_offline"),
        )
        for result, expected in cases:
            for command in ("android-account-settings", "android-account-settings-connected"):
                with self.subTest(expected=expected, command=command), \
                     patch("device_diagnostics.locate_adb", return_value="adb"), \
                     patch("device_selector.adb_command", return_value=result) as adb:
                    self.assertEqual(module.resolve_value(command, "emulator-5554"), expected)
                    adb.assert_called_once_with("adb", "devices")

    def test_account_settings_requires_existing_adb(self):
        with patch("device_diagnostics.locate_adb", return_value=None), \
             patch("device_selector.online_serials") as devices:
            self.assertEqual(module.resolve_value("android-account-settings", "emulator-5554"), "missing_adb")
        devices.assert_not_called()

    def test_account_settings_reports_failed_launch_without_retry(self):
        with patch("device_diagnostics.locate_adb", return_value="adb"), \
             patch("device_selector.online_serials", return_value=["emulator-5554"]), \
             patch("device_selector.adb_command", return_value=subprocess.CompletedProcess(
                 [], 0, "Error: unable to resolve Intent\n", "")) as adb:
            self.assertEqual(module.resolve_value("android-account-settings", "emulator-5554"), "settings_unavailable")
        adb.assert_called_once()

    def test_account_settings_requires_exact_serial(self):
        for args in ([], ["--serial", "not a serial"]):
            with self.subTest(args=args), patch.object(module, "resolve_value") as lookup:
                with self.assertRaises(SystemExit):
                    module.main(["android-account-settings", *args])
                lookup.assert_not_called()

    def test_connection_lookup_reuses_existing_emulator_connector(self):
        import setup_env
        with patch.object(setup_env, "find_adb", return_value="adb"), \
             patch.object(setup_env, "connect_emulator", return_value="emulator-5554") as connect:
            self.assertEqual(module.resolve_value("connect-device"), "emulator-5554")
        connect.assert_called_once_with("adb")

    def test_unicode_logs_are_suppressed_when_resolving_adb(self):
        import setup_env
        expected = r"D:\laragon\www\dev\google-ai\platform-tools\adb.exe"

        def mocked_find():
            print("\u25b6 Locating ADB")
            return expected

        with patch.object(setup_env, "find_adb", side_effect=mocked_find):
            self.assertEqual(module.resolve_value("adb"), expected)

    def test_encoded_result_is_ascii_under_cp1252(self):
        path = "C:\\Users\\Fran\u00e7ois\\platform-tools\\adb.exe"
        buffer = io.BytesIO()
        narrow_console = io.TextIOWrapper(buffer, encoding="cp1252", write_through=True)
        with patch.object(module, "resolve_value", return_value=path), \
             patch.object(sys, "stdout", narrow_console):
            status = module.main(["adb"])
        self.assertEqual(status, 0)
        output = buffer.getvalue().decode("ascii").strip()
        self.assertTrue(output.startswith("RUNTIME_RESULT:"))
        self.assertEqual(base64.b64decode(output.split(":", 1)[1]).decode("utf-8"), path)

    def test_empty_account_output_has_stable_prefix(self):
        with patch.object(module, "resolve_value", return_value=""), \
             patch.object(sys, "stdout", new_callable=io.StringIO) as output:
            status = module.main(["play-account", "--serial", "emulator-5554"])
        self.assertEqual(status, 0)
        self.assertEqual(output.getvalue().strip(), "RUNTIME_RESULT:")

    def test_account_candidate_lookup_has_no_checkout_side_effects(self):
        import ultra0
        candidates = ["one@example.com", "two@example.com"]
        with patch.object(ultra0, "find_adb", return_value="adb"), \
             patch.object(ultra0, "pick_device"), \
             patch.object(ultra0, "available_google_accounts", return_value=candidates), \
             patch.object(ultra0, "run_trial") as billing:
            encoded = module.resolve_value("play-accounts", "emulator-5554")
        self.assertEqual(json.loads(encoded), candidates)
        billing.assert_not_called()

    def test_mumu_error_preserves_safe_guidance_without_result(self):
        from mumu_remote import MuMuError
        with patch.object(module, "resolve_value", side_effect=MuMuError("MuMu Manager not found. Install MuMu or configure MUMU_DIR.")), \
             patch.object(sys, "stdout", new_callable=io.StringIO) as output, \
             patch.object(sys, "stderr", new_callable=io.StringIO) as error:
            status = module.main(["start-mumu"])
        self.assertEqual(status, 1)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual("MUMU_RECOVERY:MuMu Manager not found. Install MuMu or configure MUMU_DIR.\n", error.getvalue())

    def test_capture_crash_has_distinct_exit_and_no_result(self):
        import ultra0
        with patch.object(ultra0, "find_adb", return_value="adb"), \
             patch.object(ultra0, "pick_device"), \
             patch.object(ultra0, "current_play_account", side_effect=ultra0.UICaptureError("Android UI capture failed")), \
             patch.object(sys, "stdout", new_callable=io.StringIO) as stdout:
            self.assertEqual(module.main(["play-account", "--serial", "emulator-5554"]), 23)
            self.assertEqual(stdout.getvalue(), "")

    def test_account_lookup_requires_serial(self):
        with self.assertRaises(SystemExit):
            module.main(["play-account"])


if __name__ == "__main__":
    unittest.main()
