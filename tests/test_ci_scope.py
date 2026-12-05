"""Regression coverage for the static CI path classifier."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts/ci/static_scope.py"
spec = importlib.util.spec_from_file_location("static_scope", SOURCE)
scope = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scope)


class StaticScopeTests(unittest.TestCase):
    def test_docs_and_images_do_not_run_runtime(self):
        for path in ("README.vi.md", "docs/USAGE.md", "images/example.png"):
            self.assertEqual(scope.classify([path]), dict(runtime=False, docs=True, research=False))

    def test_runtime_paths(self):
        for path in ("tui.py", "requirements-tui.txt", "run-all.ps1",
                     "assets/frida/billing.js", "tests/test_tui.py", "scripts/runtime-lookup.py"):
            with self.subTest(path=path):
                self.assertTrue(scope.classify([path])["runtime"])

    def test_preview_only_and_issue_template(self):
        for path in ("scripts/ci/capture_terminal.py", ".github/ISSUE_TEMPLATE/contribution.yml"):
            self.assertEqual(scope.classify([path]), dict(runtime=False, docs=False, research=False))

    def test_research_is_independent(self):
        self.assertEqual(scope.classify(["research/one-sku-study/sku_research.py"]),
                         dict(runtime=False, docs=False, research=True))

    def test_mixed_changes_union(self):
        self.assertEqual(scope.classify(["README.md", "tui.py", "research/example.json"]),
                         dict(runtime=True, docs=True, research=True))

    def test_scope_changes_and_manual_runs_fail_open(self):
        for path in scope.FULL_PATHS:
            self.assertTrue(all(scope.classify([path]).values()))
        self.assertTrue(all(scope.classify([], full=True).values()))

    def test_missing_diff_fails_open(self):
        with patch.dict("os.environ", {"EVENT_NAME": "push", "BASE_SHA": "0" * 40}):
            self.assertIsNone(scope.changed_paths())

    def test_static_push_is_main_only_and_preview_skips_promotion(self):
        workflows = SOURCE.parents[2] / ".github/workflows"
        static = (workflows / "static-checks.yml").read_text(encoding="utf-8")
        self.assertIn("push:\n    branches: [main]\n", static)
        self.assertIn("workflow_dispatch:", static)
        self.assertIn("workflow_call:", static)
        preview = (workflows / "terminal-previews.yml").read_text(encoding="utf-8")
        self.assertIn("branches-ignore: [main]", preview)

    def test_platform_pr_runs_cancel_only_superseded_pr_runs(self):
        workflows = SOURCE.parents[2] / ".github/workflows"
        for name in ("linux-offline", "macos-readonly", "windows-release-smoke"):
            with self.subTest(workflow=name):
                text = (workflows / (name + ".yml")).read_text(encoding="utf-8")
                self.assertIn(
                    "group: " + name + "-${{ github.event_name == 'pull_request' && github.ref || github.run_id }}",
                    text,
                )
                self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", text)

    def test_static_concurrency_isolates_independent_runs(self):
        workflow = SOURCE.parents[2] / ".github/workflows/static-checks.yml"
        text = workflow.read_text(encoding="utf-8")
        self.assertIn(
            "group: static-checks-${{ github.event_name == 'pull_request' && github.ref || github.run_id }}",
            text,
        )
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", text)

    def test_macos_discovery_matches_trigger_pattern(self):
        workflow = SOURCE.parents[2] / ".github/workflows/macos-readonly.yml"
        text = workflow.read_text(encoding="utf-8")
        self.assertIn("- 'tests/test_macos*.py'", text)
        self.assertIn("unittest discover -s tests -p 'test_macos*.py'", text)
        self.assertNotIn("unittest discover -s tests -p 'test_macos.py'", text)

    def test_workflows_use_supported_action_runtimes(self):
        import re
        root = SOURCE.parents[2]
        supported = {
            "checkout": 7,
            "setup-python": 7,
            "setup-node": 7,
            "upload-artifact": 7,
            "download-artifact": 8,
        }
        for workflow in (root / ".github/workflows").glob("*.yml"):
            content = workflow.read_text(encoding="utf-8")
            for name, version in re.findall(r"uses:\s*actions/([\w-]+)@v(\d+)", content):
                if name in supported:
                    with self.subTest(workflow=workflow.name, action=name):
                        self.assertGreaterEqual(int(version), supported[name])

if __name__ == "__main__":
    unittest.main()
