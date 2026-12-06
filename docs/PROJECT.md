# Repository structure, maintenance and credits

[Documentation home](README.md) · [Repository README](../README.md) · [Safety](SAFETY.md)

## Repository structure

Keep the active platform launchers and imported Python modules at the repository root. **Use `run-all.ps1` on Windows, `run-macos.sh` on macOS or `run-linux.sh` on Linux.**

| Location | Purpose |
| --- | --- |
| `run-all.ps1` | Windows entrypoint (Textual dashboard and guided CLI) |
| `run-macos.sh`, `ePlus-AI-Toolkit.command` | macOS launchers |
| `run-linux.sh` | [Linux launcher](LINUX.md) |
| `macos_runner.py` | Shared native stage adapter for macOS and Linux (Steps 0–5) |
| `tui.py`, `tui_core.py`, `ultra0.py`, `setup_env.py`, `device_selector.py`, `query_sku.py` | Active Python runtime and supporting tools; kept in place for compatibility |
| [`tools/windows/`](../tools/windows/README.md) | Optional manual Windows setup shortcut; not required for normal launch |
| [`legacy/windows/`](../legacy/windows/README.md) | Historical batch shortcuts; paid shortcuts are retired and only display a migration notice. Use the maintained launcher instead |
| `scripts/`, `assets/` | Runtime helpers and bundled Android/Frida assets |
| `tests/`, `.github/workflows/`, `docs/` | Offline regression tests, CI and reference documentation |

**Branch policy:** Features and maintenance changes target [`dev`](https://github.com/hoangsvit/google-ai/tree/dev) first. After validation, merge `dev` into `main` through a reviewed PR. Production releases are built from `main`; reorganizing files must not trigger a release.

**Rollback conflict policy:** When `main` contains a previously merged release revert, reconcile its history back into `dev` on a reviewed synchronization branch before a new `dev` → `main` promotion. Inspect the revert against the current `dev` tree; preserve the newer reviewed Windows and macOS implementation, launchers, documentation, and tests rather than accidentally reapplying the obsolete deletion. Verify the reconciled tree and CI, and never force-push or treat an ancestry-only merge as proof of production readiness.

## Documentation and contributing

- [Install guide — GitHub Wiki](https://github.com/hoangsvit/google-ai/wiki/Install)
- [Detailed setup and troubleshooting](DETAILED-GUIDE.md)
- [Original author's stage and batch-file reference](ORIGINAL-STEPS.md)
- [Historical author notes](AUTHOR-NOTES.md)
- [Full disclaimer](../DISCLAIMER.md)
- [Security and billing precautions](../SECURITY.md)
- [Contributing](../CONTRIBUTING.md) · [AI agent guidelines](../AGENTS.md) · [Third-party notices](../THIRD_PARTY_NOTICES.md)

GitHub Actions checks Python, PowerShell, Textual and mocked Frida/Billing behavior **without initiating real Google Play transactions**. Passing CI does not prove hardware compatibility or subscription eligibility.

## Credits

- **Original author:** [@gylive](https://github.com/gylive) — upstream [google-ultra](https://github.com/gylive/google-ultra), including the original Python/ADB/Frida/Google Play approach.
- **Maintainer:** [David Nguyen (@hoangsvit)](https://github.com/hoangsvit) / [ePlus.DEV](https://eplus.dev) — Windows/MuMu adaptation, terminal UI, compatibility fixes, tests and documentation.
- **Linux contributors:** [@XrayIran](https://github.com/XrayIran) submitted [PR #66](https://github.com/hoangsvit/google-ai/pull/66); [@iman-ardehali](https://github.com/iman-ardehali) authored the original four Linux commits. Authorship is preserved on `feature` and the promotion PR #84.
- [Community contributors](https://github.com/hoangsvit/google-ai/graphs/contributors)

The upstream MIT notice is retained in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md); that notice does not independently license unrelated new contributions.
