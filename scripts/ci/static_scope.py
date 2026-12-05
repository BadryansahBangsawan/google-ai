"""Classify changed paths for lightweight static CI; unknown diffs fail open."""
import os
from pathlib import PurePosixPath
import subprocess

DOC_TESTS = {
    "test_docs_navigation.py", "test_readme_locales.py",
    "test_readme_source_parity.py", "test_maintainer_docs.py",
    "test_english_only.py", "test_release_workflow.py", "test_gitignore.py",
}
FULL_PATHS = {
    ".github/workflows/static-checks.yml",
    "scripts/ci/static_scope.py", "tests/test_ci_scope.py",
}


def classify(paths, full=False):
    groups = dict(runtime=full, docs=full, research=full)
    for path in paths:
        p = PurePosixPath(path)
        if path in FULL_PATHS:
            return dict.fromkeys(groups, True)
        if (p.suffix == ".md" or path.startswith("images/") or
                path == ".gitignore" or path.startswith(".github/workflows/") or
                (p.parent == PurePosixPath("tests") and p.name in DOC_TESTS)):
            groups["docs"] = True
        if path.startswith("research/") or path == "tests/test_one_sku_research.py":
            groups["research"] = True
            continue
        if p.suffix == ".md" or path.startswith("scripts/ci/"):
            continue
        if p.parent == PurePosixPath("tests") and p.name in DOC_TESTS:
            continue
        if (
            (len(p.parts) == 1 and (p.suffix in {".py", ".ps1", ".sh", ".command", ".bat"}
                                   or p.name.startswith("requirements")))
            or path.startswith(("assets/", "modules/", "scripts/", "tests/"))
            or (path.startswith(("legacy/", "tools/")) and p.suffix == ".bat")
        ):
            groups["runtime"] = True
    return groups


def changed_paths():
    event = os.environ.get("EVENT_NAME", "")
    base = os.environ.get("BASE_SHA", "")
    if event not in {"push", "pull_request"} or not base or set(base) == {"0"}:
        return None
    try:
        # The PR checkout is the merge commit; compare it with the PR base.
        # --no-renames includes both old and new paths when files move.
        data = subprocess.check_output(
            ["git", "diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--"],
            stderr=subprocess.STDOUT,
        )
        return [os.fsdecode(p) for p in data.split(b"\0") if p]
    except (OSError, subprocess.CalledProcessError):
        return None


def main():
    paths = changed_paths()
    full = paths is None or os.environ.get("FORCE_FULL", "").lower() == "true"
    groups = classify(paths or [], full=full)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        for name, enabled in groups.items():
            print(f"{name}={str(enabled).lower()}", file=output)
    print("Static CI scope:", groups)


if __name__ == "__main__":
    main()
