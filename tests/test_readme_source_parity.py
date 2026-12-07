"""Verify translated README files track the canonical English README."""
import hashlib
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LOCALES = ("vi", "zh-CN", "ja", "ko", "es", "fr", "id", "fil", "ru")
MARKER = re.compile(r"<!-- Source README\.md git-blob: ([0-9a-f]{40}) -->")
TECHNICAL = (
    "Check Device & Offers",
    "Open Google Play",
    "Google Play", "MuMuPlayer", "Windows", "macOS", "ADB", "Frida",
    "tui_core.py", "macos_runner.py", "ultra0.py",
    "docs/README.md", "docs/MACOS-PREVIEW.md", "docs/INSTALLATION.md",
    "docs/SAFETY.md", "docs/PROJECT.md", "THIRD_PARTY_NOTICES.md",
    "legacy/windows/", "brew install android-platform-tools",
    "adb devices", "sh run-macos.sh", ".\\run-all.ps1",
    ".\\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>",
    "Remove account in Android", "Done managing",
    "docs/LINUX.md", "Ubuntu x86_64", "ADB_PATH", "python3-venv", "Android 16",
    "sh run-linux.sh --check", "sh run-linux.sh --list",
    "sh run-linux.sh --step 3", "sh run-linux.sh --sequence",
    "[!CAUTION]", "[!NOTE]", "2–4", "16.5.9",
)

class ReadmeSourceParityTests(unittest.TestCase):
    def test_all_locales_track_exact_source_blob(self):
        source = (ROOT / "README.md").read_bytes()
        # Git blobs use LF, even when Windows core.autocrlf checks out CRLF.
        source = source.replace(b"\r\n", b"\n")
        payload = ("blob " + str(len(source)) + "\0").encode("ascii") + source
        sha = hashlib.sha1(payload).hexdigest()
        for locale in LOCALES:
            with self.subTest(locale=locale):
                translated = (ROOT / ("README." + locale + ".md")).read_text(encoding="utf-8")
                self.assertEqual(
                    MARKER.findall(translated), [sha],
                    "Translation has not been synchronized with canonical README.md",
                )

    def test_full_major_section_and_technical_coverage(self):
        english = (ROOT / "README.md").read_text(encoding="utf-8")
        expected_count = len(re.findall(r"^## ", english, re.MULTILINE))
        self.assertGreaterEqual(expected_count, 10)
        for locale in LOCALES:
            with self.subTest(locale=locale):
                localized = (ROOT / ("README." + locale + ".md")).read_text(encoding="utf-8")
                self.assertGreaterEqual(len(re.findall(r"^## ", localized, re.MULTILINE)), expected_count)
                for detail in TECHNICAL:
                    self.assertIn(detail, localized, "Missing translation detail: " + detail)
                self.assertEqual(localized.count(chr(96) * 3) % 2, 0)

    def test_translation_markdown_is_clean(self):
        """Guard against artifacts from hand-edited translations.

        This is a structural check, not a substitute for review by a
        fluent speaker or an assurance of semantic translation quality.
        """
        for locale in LOCALES:
            with self.subTest(locale=locale):
                localized = (ROOT / ("README." + locale + ".md")).read_text(encoding="utf-8")
                self.assertNotIn("§", localized, "Unconverted Markdown delimiter placeholder")
                self.assertIsNone(
                    re.search(r"^## [^\n]+\*\*[^\n]+$", localized, re.MULTILINE),
                    "Heading is joined to bold body text, likely missing a newline",
                )
                self.assertIn("## 3.", localized)
                self.assertIn("## 4.", localized)
                self.assertIn("## 5.", localized)

    def test_localized_screenshot_matches_canonical_readme(self):
        """Keep the screenshot shown in all translated READMEs in sync with English."""
        english = (ROOT / "README.md").read_text(encoding="utf-8")
        screenshot_pattern = (
            r"https://github[.]com/user-attachments/assets/[0-9a-f-]+"
            r"|images/[A-Za-z0-9._-]+[.]png"
        )
        image_urls = re.findall(screenshot_pattern, english)
        self.assertEqual(len(image_urls), 1, "Expected one canonical screenshot")
        if image_urls[0].startswith("images/"):
            self.assertTrue((ROOT / image_urls[0]).is_file(), "Local README screenshot is missing")
        for locale in LOCALES:
            with self.subTest(locale=locale):
                localized = (ROOT / ("README." + locale + ".md")).read_text(encoding="utf-8")
                localized_urls = re.findall(screenshot_pattern, localized)
                self.assertEqual(
                    localized_urls, image_urls,
                    "Screenshot differs from README.md; sync the image and source marker",
                )

    def test_entry_and_update_guidance_precedes_installation_in_all_locales(self):
        for name in ("README.md", *(f"README.{locale}.md" for locale in LOCALES)):
            with self.subTest(name=name):
                content = (ROOT / name).read_text(encoding="utf-8")
                intro = content.split("git clone", 1)[0]
                for detail in ("**Pro**", "**Settings**", "**Ultra**", "Legacy steps  +",
                               "git status -sb", "git pull --ff-only", "GitHub Releases",
                               r".\run-all.ps1", "sh run-macos.sh", "sh run-linux.sh"):
                    self.assertIn(detail, intro)
                for obsolete in ("git switch main", "US$3.08", "US$2.98", "12months-eft",
                                 "Pro 12 months", "Pro +6 months"):
                    self.assertNotIn(obsolete, content)

    def test_connection_and_step_two_flow_documented_in_all_locales(self):
        for name in ("README.md", *(f"README.{locale}.md" for locale in LOCALES)):
            with self.subTest(name=name):
                content = (ROOT / name).read_text(encoding="utf-8")
                self.assertRegex(content, r"(?m)^.*Legacy steps  \+.*Start sequence")
                for label in ("adb devices", "**Ultra**", "Run this step",
                              "Verified in Google Play → Next", "Start sequence"):
                    self.assertIn(label, content)

    def test_current_dashboard_controls_and_history_documented_in_all_locales(self):
        for name in ("README.md", *(f"README.{locale}.md" for locale in LOCALES)):
            with self.subTest(name=name):
                content = (ROOT / name).read_text(encoding="utf-8")
                for detail in ("**Settings**", "**Pro**", "**Support**", "Choose account",
                               "Activity history", "logs/stage-history/",
                               "Retry connection", "Retrying…", "**Reload**",
                               "Run this step", "Check subscription", "Due today",
                               "Upcoming charges", "Add Ultra", "Strip base", "↺"):
                    self.assertIn(detail, content)

    def test_credits_are_centralized(self):
        for target in ("CONTRIBUTORS.md", "THIRD_PARTY_NOTICES.md"):
            self.assertTrue((ROOT / target).is_file(), target)
        credits = (ROOT / "CONTRIBUTORS.md").read_text(encoding="utf-8")
        for attribution in ("https://github.com/gylive/google-ultra",
                            "https://github.com/gylive", "https://github.com/hoangsvit",
                            "David Nguyen (@hoangsvit)", "https://eplus.dev",
                            "https://github.com/XrayIran", "https://github.com/iman-ardehali",
                            "https://github.com/hoangsvit/google-ai/pull/66",
                            "https://github.com/hoangsvit/google-ai/pull/84",
                            "(THIRD_PARTY_NOTICES.md)",
                            "https://github.com/hoangsvit/google-ai/graphs/contributors"):
            self.assertIn(attribution, credits)
        for name in ("README.md", *(f"README.{locale}.md" for locale in LOCALES)):
            with self.subTest(name=name):
                content = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn("(CONTRIBUTORS.md)", content)
                self.assertIn("(THIRD_PARTY_NOTICES.md)", content)
        self.assertIn("(CONTRIBUTORS.md)", (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8"))

    def test_english_alias_links_to_root_source(self):
        self.assertIn("(README.md)", (ROOT / "README.en.md").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
