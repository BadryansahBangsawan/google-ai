"""macOS port tests. All Android/checkout interactions are mocked."""
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import macos_runner
from tui_core import command_for_step


class MacStageAdapterTests(unittest.TestCase):
    def setUp(self):
        # Exercise macOS compatibility independently of the CI host OS.
        platform_patcher = patch("macos_runner.sys.platform", "darwin")
        platform_patcher.start()
        self.addCleanup(platform_patcher.stop)

    def test_legacy_cli_is_retired_before_device_preflight(self):
        for platform in ("darwin", "linux"):
            for step in range(2, 6):
                with self.subTest(platform=platform, step=step), \
                     patch("macos_runner.sys.platform", platform), \
                     patch("macos_runner.preflight") as preflight, \
                     patch("macos_runner.run_engine") as engine, \
                     contextlib.redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(macos_runner.main(["--step", str(step), "--confirmed", "--active-confirmed"]), 1)
                    self.assertIn("Legacy Pro checkout has been retired", errors.getvalue())
                    preflight.assert_not_called()
                    engine.assert_not_called()

    def test_android_details_query_uses_selected_device(self):
        result = subprocess.CompletedProcess([], 0, "14\n34\narm64-v8a\n", "")
        with patch("macos_runner.subprocess.run", return_value=result) as run:
            with patch("builtins.print") as output:
                macos_runner.show_android_details("/tools/adb", "emulator-5554")
        self.assertEqual(run.call_args.args[0][:4], ["/tools/adb", "-s", "emulator-5554", "shell"])
        output.assert_called_once_with("Android 14 (SDK 34), ABI arm64-v8a", flush=True)

    def test_only_diagnostic_stage_commands_are_supported(self):
        for step in (-1, 2, 3, 4, 5, 6, True, "2"):
            with self.subTest(step=step), self.assertRaises(ValueError):
                macos_runner.stage_command(step, "emulator-5554", "alice@example.com")
        self.assertIn("--check", macos_runner.stage_command(0, "emulator-5554"))
    def test_list_never_opens_checkout(self):
        cmd = macos_runner.stage_command(1, "emulator-5554")
        for flag in ("--list", "--no-add", "--no-switch"):
            self.assertIn(flag, cmd)
        for forbidden in ("--force", "--stack", "--confirmed"):
            self.assertNotIn(forbidden, cmd)

    def test_play_account_is_read_from_exact_lookup_result(self):
        token = base64.b64encode(b"alice@example.com").decode("ascii")
        response = type("Result", (), {
            "returncode": 0, "stdout": f"RUNTIME_RESULT:{token}\n"
        })()
        with patch("macos_runner.subprocess.run", return_value=response) as invoke:
            self.assertEqual(macos_runner.read_play_account("device-1", {}), "alice@example.com")
            self.assertIn("play-account", invoke.call_args.args[0])
            self.assertEqual(invoke.call_args.args[0][-2:], ["--serial", "device-1"])

    def test_retired_internal_stage_cannot_reach_engine(self):
        for step in range(2, 6):
            with self.subTest(step=step), patch("macos_runner.run_engine") as engine:
                with self.assertRaisesRegex(RuntimeError, "retired"):
                    macos_runner.run_stage(step, "device-b", {}, confirmed=True,
                                           active_confirmed=True, expected_device="device-a")
                engine.assert_not_called()
    def test_tui_core_mac_passes_verified_device(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "macos_runner.py").write_text("# mock", encoding="utf-8")
            with patch("tui_core.sys.platform", "darwin"):
                command = command_for_step(3, root, account="alice@example.com", device="device-a")
                self.assertEqual(command[command.index("--expected-device") + 1], "device-a")
                self.assertEqual(command[command.index("--expected-account") + 1], "alice@example.com")

    def test_darwin_dashboard_routes_selected_step_with_identity_binding(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "macos_runner.py").touch()
            (root / "ultra0.py").touch()
            with patch("tui_core.sys.platform", "darwin"):
                for step in range(5):
                    with self.subTest(step=step):
                        if step >= 2:
                            command = command_for_step(step, root, account="verified@example.test", device="fixture-device")
                            self.assertEqual(command[command.index("--expected-account") + 1], "verified@example.test")
                            self.assertEqual(command[command.index("--expected-device") + 1], "fixture-device")
                            self.assertEqual(command.count("--stage"), 1)
                        else:
                            command = command_for_step(step, root)
                            self.assertNotIn("--stage", command)
                        self.assertNotIn("--force", command)

    def test_reports_must_be_fresh(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(macos_runner, "REPORT_DIR", Path(temp)):
                path = Path(temp) / "current.json"
                path.write_text(json.dumps({"status": "listed"}), encoding="utf-8")
                with self.assertRaises(RuntimeError):
                    macos_runner.fresh_report("current.json", time.time_ns() + 1_000_000_000)

    def test_macos_adapter_shows_friendly_error_and_private_tui_marker(self):
        for tui_mode in (False, True):
            with self.subTest(tui_mode=tui_mode):
                output = io.StringIO()
                errors = io.StringIO()
                environment = {"EPLUS_TUI": "1"} if tui_mode else {"EPLUS_TUI": ""}
                with patch.dict(os.environ, environment):
                    with patch("macos_runner.preflight",
                               side_effect=RuntimeError("No online Android device. Check adb devices.")):
                        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                            self.assertEqual(macos_runner.main(["--step", "1"]), 1)
                self.assertIn("Android device is not connected", errors.getvalue())
                self.assertNotIn("RuntimeError:", errors.getvalue())
                self.assertNotIn("EPLUS_ISSUE:", errors.getvalue())
                self.assertEqual("EPLUS_ISSUE:device_missing" in output.getvalue(), tui_mode)

    def test_launcher_help_is_explicit_about_real_charges(self):
        src = (Path(__file__).resolve().parents[1] / "run-macos.sh").read_text(encoding="utf-8")
        self.assertIn("Steps 2–4 can submit real charges", src)
        self.assertIn("sh run-macos.sh", src)
        self.assertNotIn("ultra0.py --force", src)


class MacTuiTests(unittest.IsolatedAsyncioTestCase):
    async def test_macos_exposes_only_plan_a_steps_and_never_auto_runs(self):
        from textual.widgets import Button, Select
        from tui import GoogleAITUI
        with tempfile.TemporaryDirectory() as temp:
            with patch("tui.is_macos_platform", return_value=True):
                app = GoogleAITUI(repo=Path(temp), selected_step=3)
            with patch("tui.subprocess.Popen") as child:
                async with app.run_test(size=(100, 30)) as pilot:
                    await pilot.click("#tab_ultra")
                    await pilot.pause()
                    self.assertEqual(app.query_one("#step", Select).value, 3)
                    self.assertEqual([node.id for node in app.query("#progress Static")],
                                     [f"stage_{step}" for step in range(2, 5)])
                    self.assertEqual([node.id for node in app.query("#settings_group .workflow-step")],
                                     ["stage_0", "stage_1"])
                    self.assertFalse(app.query("#mode"))
                    self.assertFalse(app.query_one("#step", Select).disabled)
                    self.assertFalse(app.busy)
                    await pilot.pause()
                child.assert_not_called()

    async def test_macos_tui_requires_checkout_approval_modal(self):
        from tui import GoogleAITUI, Approval
        with tempfile.TemporaryDirectory() as temp:
            with patch("tui.is_macos_platform", return_value=True):
                app = GoogleAITUI(repo=Path(temp), selected_step=3)
            with patch("tui.subprocess.Popen") as child:
                async with app.run_test(size=(100, 30)) as pilot:
                    app._offer_check_ready = True
                    app._offer_ready_account = "verified@example.test"
                    app._offer_ready_device = "fixture-device"
                    app._confirm_stage(3, False)
                    await pilot.pause()
                    self.assertIsInstance(app.screen, Approval)
                    self.assertFalse(app.busy)
                child.assert_not_called()


if __name__ == "__main__":
    unittest.main()
