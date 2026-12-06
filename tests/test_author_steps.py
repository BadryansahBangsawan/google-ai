"""Offline guardrails for the maintained Windows launcher and retired checkout."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class OriginalProStageTests(unittest.TestCase):
    def test_direct_paid_cli_is_retired_before_preflight(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        guard = ps.index('if ($AllStages -or $Step -ge 2) {')
        self.assertLess(ps.index('if ($useTui) {'), guard)
        self.assertLess(guard, ps.index('$startedAt = Get-Date'))
        self.assertIn('Legacy Pro checkout has been retired', ps[guard:guard + 300])

    def test_legacy_stage_table_and_checkout_loop_are_removed(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertNotIn("Get-ProCheckoutStages", ps)
        self.assertNotIn("Confirm-Exact", ps)
        self.assertNotIn('$args += "--stack"', ps)
        self.assertNotIn("Optional original Pro subscription steps", ps)
        self.assertIn('"--catalog-only", "--serial", $Serial', ps)
    def test_dashboard_step_selection_does_not_start_checkout_in_wrapper(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertIn('$tuiArgs += @("--step",', ps)
        self.assertIn('$tuiArgs += "--sequence"', ps)
        self.assertLess(ps.index('if ($useTui) {'), ps.index('$startedAt = Get-Date'))
    def test_original_author_and_maintainer_attribution(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        notice = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        credits = (ROOT / "CONTRIBUTORS.md").read_text(encoding="utf-8")
        self.assertIn("(CONTRIBUTORS.md)", readme)
        self.assertIn("github.com/gylive/google-ultra", credits)
        self.assertIn("David Nguyen (@hoangsvit)", credits)
        self.assertIn("Original: @gylive", ps)
        self.assertIn("Maintained: @hoangsvit", ps)
        self.assertIn("Copyright (c) 2026 gylive", notice)
        self.assertIn("MIT License", notice)

    def test_compact_terminal_defaults_and_detailed_mode(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn('$PSBoundParameters.ContainsKey("Debug")', ps)
        self.assertIn('if ($ShowDebug)', ps)
        self.assertNotIn('[switch]$Debug', ps)
        self.assertNotIn('[switch]$Detailed', ps)
        self.assertIn('if ($script:RunLog)', ps)
        helper = (ROOT / "scripts/user-errors.ps1").read_text(encoding="utf-8")
        self.assertIn("payment_security_blocked", helper)
        self.assertIn('if ($ShowDebug -or ($Step -eq 1 -and -not $AllStages))', ps)
        self.assertIn('Run-Command $Python @("ultra0.py", "--catalog-only"', ps)
        # Advanced CLI examples live in the full usage guide, not the short overview.
        usage = (ROOT / "docs/USAGE.md").read_text(encoding="utf-8")
        self.assertIn("-Debug", usage)
        self.assertIn("(docs/USAGE.md)", readme)
        self.assertIn("https://eplus.dev", ps)
        credits = (ROOT / "CONTRIBUTORS.md").read_text(encoding="utf-8")
        self.assertIn("(CONTRIBUTORS.md)", readme)
        self.assertIn("https://eplus.dev", credits)

    def test_friendly_user_error_mapping_preserves_checkout_safety(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertIn('scripts/user-errors.ps1', ps)
        self.assertIn('Show-UserIssue -Code $issueCode', ps)
        self.assertIn('Get-FailureCode -ErrorMessage $rawError', ps)

    def test_mumu_recovery_filter_accepts_configuration_hint(self):
        import re
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        pattern = re.search(r"-match '([^']*MUMU_RECOVERY:[^']*)'", ps).group(1)
        self.assertIsNotNone(re.fullmatch(pattern, "MUMU_RECOVERY:MuMu Manager not found. Install MuMu or configure MUMU_DIR."))
        self.assertIsNone(re.fullmatch(pattern, "MUMU_RECOVERY:private@example.com"))
        self.assertIsNone(re.fullmatch(pattern, "MUMU_RECOVERY:127.0.0.1:16384"))
        self.assertIsNone(re.fullmatch(pattern, "Untrusted MUMU_DIR message"))

    def test_reconnect_keeps_exact_selected_transport(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertIn('$Serial -and $online -cnotcontains $Serial -and $Serial -match', ps)
        self.assertIn('$null = & $Adb connect $Serial 2>$null', ps)
        self.assertIn('if ($online -cnotcontains $Serial)', ps)
        self.assertIn('if ($online.Count -eq 0 -and -not $Serial)', ps)

    def test_no_checkout_by_default(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertIn("[int]$Step = 1", ps)
        self.assertIn('[switch]$Cli', ps)
        self.assertIn('$useTui = $Tui -or', ps)
        self.assertIn('$PSBoundParameters.ContainsKey("Step")', ps)
        self.assertIn('if ($ListOnly -or ($Step -eq 1 -and -not $AllStages))', ps)

    def test_uses_verified_account_from_step_one_if_preflight_misses_it(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        ultra = (ROOT / "ultra0.py").read_text(encoding="utf-8")
        self.assertIn('rec["detected_play_account"] = cur or ""', ultra)
        self.assertIn('Read-PythonReport "current"', ps)
        self.assertIn('if (-not $playAccount -and $listedAccount)', ps)
        self.assertIn('$playAccount = $listedAccount', ps)
        self.assertIn('if ($playAccount -and $listedAccount -and $playAccount -cne $listedAccount)', ps)

    def test_diagnostic_does_not_assign_to_powershell_automatic_pid(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertIn("$googleOnePid =", ps)
        self.assertIn("if ($googleOnePid -match", ps)
        import re
        self.assertIsNone(re.search(r"\$pid\s*=", ps, flags=re.IGNORECASE))

    def test_retired_flags_fail_closed(self):
        ps = (ROOT / "run-all.ps1").read_text(encoding="utf-8")
        self.assertIn('if ($AllStages -or $Step -ge 2) {', ps)
        self.assertIn('Stop-Workflow "-Force is retired.', ps)
        self.assertNotIn('$args += "--force"', ps)
        self.assertIn('Cannot select a single Android device automatically.', ps)

if __name__ == "__main__":
    unittest.main()
