# ePlus AI Toolkit

**Languages:** **English** · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

A terminal toolkit for **Windows, macOS and Linux** to inspect Google One offers and review Google AI subscription changes through Android, ADB, Frida and Google Play. Windows uses a PowerShell/Python launcher; macOS and Linux use native shell launchers with a shared Python adapter.

![ePlus AI Toolkit — latest startup dashboard](images/terminal-ui-overview.png)

*Latest CI-generated dashboard. [View all terminal previews](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). All accounts, offers and checkout results are simulated; no live payment was performed.*

> [!CAUTION]
> **Unofficial project. Potential billing charges.** dashboard Steps **2–4** can open a real Google Play checkout for manual confirmation. Older CLI scripts may automatically initiate purchases; use the maintained dashboard. Verify the exact account, today's charge, future pricing and renewal date directly in Google Play. Offer listings and checkout messages alone cannot establish eligibility or confirm a subscription.

> [!NOTE]
> **Total initial cost — potentially as low as US$3.08 (including tax).** According to the maintainer, the entire subscription-change workflow may cost only **US$3.08** upfront if subsequent changes incur no additional charges. The documented initial subscription to **30 GB + Gmail Professional Add-on** is US$0.89/month + US$2.00/month, plus US$0.14 state sales tax and US$0.05 local sales tax, totaling **US$3.08/month** for that initial bundle. This is a real subscription charge, not a card verification hold or the recurring price of Google AI Ultra. The receipt documents only the initial bundle; it does not establish the cost or success of later changes. Taxes, eligibility, additional charges and renewal prices may vary. Review each Google Play checkout before confirming. Continued access and refunds are not guaranteed.

## Disclaimer

**ePlus AI Toolkit is an independent, unofficial project** and is not affiliated with, endorsed by or supported by Google, Google Play, Google One, NetEase or MuMuPlayer.

The software is provided **as is**, without guarantees of subscription eligibility, pricing or continued access, payment outcomes, account safety or emulator compatibility. **Dashboard Steps 2–4 can initiate real charges**, and setup may alter Android, Frida or network settings. Use it only with authorized accounts and devices, comply with applicable terms and laws, and verify every payment and renewal directly in Google Play. Stop/Exit does not undo a submitted checkout.

Read the **[full disclaimer](DISCLAIMER.md)** and [security precautions](SECURITY.md) before use. These notices do not remove any liability that cannot legally be excluded.

## Install and prepare

**Choose instructions for your operating system.** Windows runs PowerShell; macOS and Linux run native Terminal shells (zsh/bash or sh). **PowerShell is not required on macOS or Linux.**

| Software / configuration | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Terminal and shell | **PowerShell 5.1+** | Built-in **Terminal**, using **zsh** or **bash**; **no PowerShell** | **Terminal (sh/bash)**; no PowerShell |
| Python | **3.10+** (command: `python`) | **3.10+** (command: `python3`); launcher creates a local `.venv` | **3.10+** (`python3`), local `.venv` |
| Git | Install Git for Windows | Install Git (Xcode Command Line Tools or Homebrew are options) | Git from package manager |
| Android connection | Rooted, ADB-enabled Android instance; **MuMuPlayer for Windows** is supported by the project workflow | Rooted Android device or compatible emulator; **MuMuPlayer Pro for Mac** is an Apple Silicon option, not an Intel Mac solution | Rooted USB Android device, one authorized ADB connection |
| Android apps | Google Play Store and Google One, signed in to the intended account | Same; must be available on the chosen Android device/emulator | Google Play Store and Google One on the phone |
| ADB / Platform-Tools | Launcher can locate/download ADB when needed | Install separately, e.g. `brew install android-platform-tools`; verify with `adb devices` | Install Platform-Tools separately; `PATH` or `ADB_PATH` |
| Frida | **16.5.9**, prepared by the Windows setup helper as needed | **16.5.9**, installed into the local `.venv` by the Mac launcher; Android-side compatibility must be checked | **16.5.9**, Android 16+ blocked |
| Start command | `.\run-all.ps1` | `sh run-macos.sh` (or `ePlus-AI-Toolkit.command`) | `sh run-linux.sh` |

All three platforms need an authorized, correctly configured Android environment. The shared dashboard exposes Steps 0–4. Real Mac/MuMu checkout and Linux rooted-device end-to-end tests remain **unverified**. See the [Windows guide](docs/INSTALLATION.md), [macOS guide](docs/MACOS-PREVIEW.md) and [Linux guide](docs/LINUX.md).

### Windows requirements

- **Windows** with PowerShell **5.1+** and Python **3.10+**.
- **MuMuPlayer installed separately**, started with an Android instance that permits root and ADB access.
- **Google Play Store** and **Google One** installed and signed into the intended Google account inside Android.
- A connection to Android through ADB. The toolkit can locate or download **Android SDK Platform-Tools** when ADB is missing; it does **not** install the Android emulator.
- A compatible **Frida 16.5.9** host/device environment. The setup helper can prepare Frida, but compatibility depends on the emulator and Android version.

### Step 1 — Install MuMuPlayer

**MuMuPlayer is neither included in this repository nor automatically downloaded by the toolkit.**

Download it from the **[official MuMuPlayer website (NetEase)](https://www.mumuplayer.com/download/)**, choose the Windows edition, and install it yourself. Avoid third-party download mirrors.

Start MuMuPlayer, enable root and ADB debugging for the Android instance, and ensure Google Play Store and Google One are available. Sign into the Google account you intend to check.

For illustrated setup instructions, use the **[Install guide on this project's GitHub Wiki](https://github.com/hoangsvit/google-ai/wiki/Install)**.

### Step 2 — Get the toolkit

Open **PowerShell** in the folder where you want to install the toolkit:

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

If you already cloned the repository, update it before starting:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

The no-argument command opens the Textual dashboard, installing its pinned dependency on first launch if needed. When you run a check, the environment helper can also install or locate ADB and the pinned Frida version. **You generally do not need to execute `setup_env.py` manually first.** Environment preparation may install tools or adjust Android/Frida/emulator settings.

If the terminal shows an ADB error, confirm that MuMu is running and Android debugging is enabled. Where ADB is on your PATH, you can verify the connection with:

```powershell
adb devices
```

The device must show as `device`, not `offline` or `unauthorized`. If ADB is not on PATH, let the toolkit locate/install Platform-Tools or follow the [detailed troubleshooting guide](docs/DETAILED-GUIDE.md).

### Alternative: use a published release if the latest source fails

If you encounter errors when running the latest repository version, you can try a **previously published release** from [GitHub Releases](https://github.com/hoangsvit/google-ai/releases). Open a release, read its notes, and download the available Windows package **if one is attached**. If the release only provides GitHub's automatic **Source code (zip)** archive, download and extract that ZIP, open PowerShell in the extracted folder, and run:

```powershell
.\run-all.ps1
```

A **source ZIP is not a prebuilt `.exe` or installer**. Keep the release in a **separate folder** from your current clone so you can compare versions and roll back without overwriting files. Release builds may lack newer bug fixes, and they still require Windows, Python, MuMuPlayer, ADB/Frida and the same billing precautions. If the error persists, check [Troubleshooting](#troubleshooting-and-results) or [report an issue](https://github.com/hoangsvit/google-ai/issues).

## macOS — Install and run

**macOS uses Terminal (zsh/bash), not PowerShell.** Do not run `.ps1` / `.bat` launchers or the Windows-only `setup_env.py` on a Mac.

The native [macOS launcher](docs/MACOS-PREVIEW.md) opens the shared Textual dashboard with **Steps 0–4** without using the Windows PowerShell setup helper. Steps 2–4 can create real Google Play charges. Each requires a separate confirmation, an identifiable current Play account and a matching offer. The native adapter rejects `--force`.

**Requirements:** macOS, **Git**, Python 3.10+, Android SDK Platform-Tools/ADB (Homebrew: `brew install android-platform-tools`), and a rooted Android device/emulator with Google Play Store and Google One. **MuMuPlayer Pro for Mac supports Apple Silicon**; Intel Macs require another compatible rooted Android setup.

Open **Terminal** and install from the default repository branch:

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

The launcher prepares Textual and Frida 16.5.9 in a local `.venv`. Optional commands: `sh run-macos.sh --check` (Android/Frida check; may alter settings), `sh run-macos.sh --list` (offers only), and `sh run-macos.sh --step 2` (preselect Step 2 in the TUI; **does not automatically pay**). The `ePlus-AI-Toolkit.command` file is a Finder-friendly Terminal launcher, **not a signed or notarized .app**.

The macOS dashboard requires explicit confirmation for Steps 2–4. Real Mac/MuMu checkout and subscription activation remain unverified. [Full macOS guide](docs/MACOS-PREVIEW.md).


## Linux — Install and run

On Ubuntu x86_64, install Git, Python 3.10+ with `venv` and `pip`, and Android SDK Platform-Tools. Put `adb` on `PATH` or set `ADB_PATH` to its executable. Connect a rooted Android phone with Google Play Store and Google One over USB. Enable USB debugging, unlock the phone, and approve the authorization prompt. Check that ADB reports one device with status `device`.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

The `main` branch is the stable entrypoint for Linux. The launcher opens the dashboard and installs pinned Textual and Frida 16.5.9 dependencies into a local `.venv`. If Ubuntu cannot create that environment, install `python3-venv` or the venv package for your Python version.

- `sh run-linux.sh --check` runs Step 0, which can modify Android, Frida or network settings.
- `sh run-linux.sh --list` runs Step 1 to list offers without requesting checkout. It can also prepare the Android environment.
- `sh run-linux.sh --step 3` opens Advanced controls with Step 3 selected. `sh run-linux.sh --sequence` opens guided controls starting at Step 2. Neither starts a stage on launch.

**Android 16 and later:** The Linux launcher stops before device setup because pinned Frida 16.5.9 predates Android 16 support. **Diagnose Android connection** remains available for USB checks.

**Dashboard Steps 2–4 can incur real Google Play charges.** Each requires separate approval, a verified current Play account and a matching offer. Verify the subscription and renewal date in Google Play before continuing in guided mode. Linux checkout coverage uses mocks. An end-to-end device check is pending. [Linux setup, USB troubleshooting and verification](docs/LINUX.md).


## Choose a plan — Ultra or Pro

The dashboard has **Settings**, **Ultra** and **Pro** tabs. By default, **Ultra** offers a one-shot bundle scan and paid checkout using the plan dropdown (`Ultra 30 TB · g1.ai.pro` or `Ultra 20 TB · g1.20tb.v2`) and **Run this step**, while **Legacy steps  +** reveals the guarded three-step Plan A workflow ([Ultra one-shot bundle guide](docs/ultra-bundle-checkout.md)). The **Pro** tab (`Scan and review Pro offers`) scans zero-price Pro trial offers and displays selection controls; Continue requests an Android checkout, without guaranteeing success.

> [!WARNING]
> **Antigravity compatibility warning:** Community reports associate the 15-month Pro trial (`g1.2tb.ai.15months_eft`) with restricted access to advanced Antigravity models. Google has not confirmed a SKU-specific restriction. Other trials are not guaranteed to work with Antigravity; verify benefits through official Google services.

In **Ultra** (default one-shot flow), choose `Ultra 30 TB · g1.ai.pro` or `Ultra 20 TB · g1.20tb.v2` and select **Run this step** to verify the active Google Play account and query the 17 Pro trial candidates plus the selected Ultra SKU (excluding 15-month and 18-month trials). Eligible `$0` first-phase trials are sorted shortest-first with the paid monthly Ultra offer last, then shown in a review dialog before **Continue** opens one Google Play checkout (`Opening...`). In **Pro**, select **Run this step** beside **Scan and review Pro offers**, then use **All Offers** (default), **Exclude 15-Month Offer**, or **Custom Selection**. Filters change the review selection. Selection behavior is covered by offline tests, not live Android checkout tests. Displayed offers do not establish eligibility. Use **Continue** to review and subscribe to an eligible offer through Google.

The status changes from **Ready** to **Scanning**, then **Review**. Continue requests a checkout on Android; a successful launch is not guaranteed. A failed scan or checkout launch shows **Failed**; an empty Pro scan shows **Completed** with no offers. Press Cancel or Esc to cancel the review and return to **Ready** without starting checkout. If no rows are selected, Continue is disabled. Completed means a successful empty Pro scan or that checkout opening was reported. Neither confirms subscription activation. If the result is unknown, check Google Play before retrying.

| | **Ultra** | **Pro** |
|---|---|---|
| Dashboard tab | **Ultra** — default one-shot bundle (`30 TB` `g1.ai.pro` or `20 TB` `g1.20tb.v2`), plus **Legacy steps  +** (CLI/history Steps 2–4) | **Pro** — one step, **Run this step** |
| What it does | One-shot bundles `$0` Pro trials + selected paid Ultra last; **Legacy steps  +** starts from **30 GB + Gmail Add-on**, replaces Gmail Add-on with **Ultra**, then removes **30 GB** | Scans Pro trial offer metadata and shows selection controls |
| Money needed | A real subscription charge. One-shot bills the full local monthly Ultra price upfront; the documented Plan A initial bundle is US$3.08, as described at the top of this README | Google determines the price and any card verification requirement; review the official checkout |
| Before checkout | Separate approval dialog (shows items, prices and warnings) for each checkout | Displays observed offers with Continue and Cancel; Google One and Google Pay may be closed on Android |
| Final confirmation | You confirm in Google Play | Continue requests an Android checkout; review actual terms before confirming anything. The toolkit does not automatically confirm a subscription |
| Account | Reads the active Play account; Plan A Steps 3–4 require a matching prior purchase | Eligibility is determined by Google |
| Renewal | Per Google Play | Review the terms in Google One / Google Play |
| Result | Verify in Google Play | Verify in Google One or Google Play subscriptions; eligibility is not guaranteed |

Neither tab guarantees eligibility, a free subscription or a refund. The one-shot Ultra bundle and Pro flows have not been verified on real Windows, macOS or Linux devices or on live Google Play.

## Use the dashboard (recommended)

### Start with Check Device & Offers

1. In **Settings**, select **Check Device & Offers**. It invokes **Step 1 — Available offers**, intended to *list* offers rather than initiate checkout.
2. Watch **Live Status** for the stage, elapsed time, current activity and result. **Debug** reveals execution output. A warning after 30 seconds without new output indicates inactivity, **not proof of a hang**.
3. Check the account and offer information on the Android screen. A listed offer is **not** a guarantee of eligibility or a successful subscription.
4. Open **Ultra** (for the `30 TB` / `20 TB` one-shot dropdown or **Legacy steps  +**) or **Pro** (`Scan and review Pro offers`). Both tabs use **Run this step**.

In the dashboard, **Check Device & Offers** runs one read-only query for `g1.30gb`, `g1.workspace_addon` and `g1.ai.pro`. The results show single-phase paid monthly plans returned by Google Play. Scroll the offer list to review them. Use **Stop check** or Exit to request cancellation. A listed plan does not verify eligibility or authorize payment. See [SKU inspection](docs/SKU-EXPLORER.md).

While the dashboard is idle, it checks existing ADB connections about every five seconds. If ADB or Android is unavailable, a popup explains what to check. It checks again automatically and updates the device status; reconnecting alone does not unlock paid steps. Monitoring pauses during a running step and other dialogs. It does not install or connect devices in the background, though `adb devices` may start the local ADB server.

On Windows, **Check Device & Offers** looks for ADB and, if necessary, attempts to download official Android SDK Platform-Tools. Downloads or installation can fail; check **Debug** if they do. On macOS, install Platform-Tools following the Mac instructions. Install and start MuMu separately, enable root and ADB debugging, and sign in to Google Play and Google One.

### Run or verify a subscription change

In **Ultra**, select `Ultra 30 TB · g1.ai.pro` or `Ultra 20 TB · g1.20tb.v2` and select **Run this step** to prepare the one-shot bundle checkout ([Ultra one-shot bundle guide](docs/ultra-bundle-checkout.md)). To use the three-step Plan A workflow instead, expand **Legacy steps  +**, where Ultra Steps **1–3** correspond to CLI and history Steps **2–4**. The device and offer check in **Settings** is optional. Each paid action checks the device and active Play account. Use **Choose account** to specify an account.

- **Step 2 — Initial** opens checkout for **30 GB + Gmail Add-on**. Use it when that bundle is neither active nor pending.
- **Step 3 — Add Ultra** keeps **30 GB** and replaces **Gmail Add-on** with **Ultra**. The selected Play account needs a matching **30 GB + Gmail Add-on** purchase.
- **Step 4 — Strip base** removes **30 GB** and keeps **Ultra**. The selected Play account needs a matching **30 GB + Ultra** purchase. Google Play may schedule the removal for renewal.

The dashboard can match a bundle purchased outside the toolkit through Google Play records on the selected account. Review the intended items, **Due today**, **Upcoming charges** and the effective date. Google Play displays the actual charge and renewal price for the change.

Each paid step opens a separate approval. Confirm manually in Google Play, check the resulting subscription, then select **Check subscription** in the toolkit. If a transaction is pending or the tool stops after you submitted checkout, review the order in Google Play before trying again. In guided mode, only select **Verified in Google Play → Next** when you have verified the current change. [Detailed usage guide](docs/USAGE.md) · [Google Play Subscriptions](https://play.google.com/store/account/subscriptions) · [Google Play order history](https://support.google.com/googleplay/answer/2850369?hl=en).

**Important distinction:** Step 1 does not initiate a purchase, but underlying environment preflight can still install or repair ADB/Frida and change emulator/network settings. **Step 0 — Environment** is a setup/diagnostics stage, not a purchase-free guarantee of zero local side effects.

The **Ultra** progress row highlights the running step. A **Verified** marker appears after you confirm the step in Google Play. The device and account cards update from observed output and mask account identifiers. The header shows the installed release version or short commit ID next to the toolkit name. Compare a release version with [GitHub Releases](https://github.com/hoangsvit/google-ai/releases). The header also shows the local date, time and UTC offset. The footer groups **Debug**, **Run** and **Quit** on the left. On the right, **Support** has separate Telegram links for **Announcements** and **Group Chat**. At startup, **Settings** checks a Git checkout against GitHub’s `main` branch and a release ZIP against the latest stable release. The check reports available updates or diverged history and leaves local files unchanged. A tagged release shows its version exactly. A checkout on `main` after a release adds the commit ID to the previous stable version, and other untagged checkouts use a `dev-` prefix.

The Device card shows the Android release, SDK, CPU ABI and ADB transport when available. Hover for details. **Choose account**, beside the Account card, lists signed-in Android account candidates. Select the intended profile in Play Store and Google One before retrying the selected step. The toolkit verifies the active Play account separately.

On Windows, with only the intended MuMu instance connected over ADB, open **Choose account** and select **Remove account in Android**. Select the account in Android settings and confirm **Remove account**. This removes the account and its synced data from that instance. Google Play subscriptions are managed separately. Return to the dashboard, select **Done managing**, and run Step 1 for the account you intend to use. For PowerShell, close the dashboard after the current stage finishes and run `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>` with the serial from `adb devices`.

The action panel fits its controls and **Live Status** shows the latest activity first. **Debug** opens a log that follows new output. **Live Status** shows the running step and elapsed time.

**Activity history** shows stage starts, results and the user's **Verified in Google Play → Next** action saved under `logs/stage-history/`. Startup restores the latest saved history. Selecting an account loads its own history. **↺** marks a previously attempted step. The toolkit checks the current device and account for each paid step. Confirm subscription changes directly in Google Play.

The dashboard shows a connection notice if Android is unavailable at startup or disconnects while the dashboard is idle. Once dismissed, the notice only reappears after the connection state changes.

**Retry connection** in the disconnected-device popup shows **Retrying…** and elapsed seconds. On Windows it tries the existing local emulator connection routine; Windows stages also attempt reconnection when no ADB device is online. **Got it** dismisses the popup. During read-only checks, a failed app startup gets one restart attempt. If recovery fails, close and reopen MuMu, wait for Android to boot and repeat Step 1. In the Windows dashboard, Steps 1–4 reopen Google Play Store and Google One before reading offers or starting a subscription change. **Reload** in **Settings** restarts the idle dashboard with local code and begins a new session.

### Additional run options

**Run this step** runs only the selected step. If the launcher opens the dashboard in guided mode, **Start sequence** starts at the selected Ultra step.

All checkout stages on the dashboard require **explicit approval per stage**. After a stage reports that it attempted to submit checkout, check the real Google Play subscription and renewal date. The tool cannot independently confirm a successful activation or extension. Only press **Verified in Google Play → Next** if the change has actually been verified. The next stage still requires separate approval. Failed or ambiguous results do not authorize advancing.

| Step | Purpose | Checkout risk |
| --- | --- | --- |
| **0 — Environment** | Diagnose/prepare Android, ADB and Frida | No subscription checkout; local/emulator changes possible |
| **1 — Available offers** | Query offers for the active Google Play account | No subscription checkout; preflight changes possible |
| **2 — Initial** | Subscribe to 30 GB + Gmail Add-on | **May start real checkout** |
| **3 — Add Ultra** | Keep 30 GB and replace Gmail Add-on with Ultra | **May start real checkout** |
| **4 — Strip base** | Remove 30 GB and keep Ultra | **May start real checkout** |

If Google Play already shows the required bundle, use the matching change stage. Always check the actual prices and renewal date before confirming.

### Controls, Stop and Exit

While a stage is running, **Check Device & Offers**, Run, Run mode and Step selection are locked so another stage cannot be started. The **Debug** log remains accessible.

- **Stop check (Steps 0–1):** requests cancellation of the local process tree. Cancellation can fail if a child process is stuck; inspect technical details.
- **Stop scan (Ultra and Pro tabs):** ends the read-only scan process tree while **Run this step** is scanning offers without opening checkout (on **Ultra**, **Stop scan** replaces **Run this step** in the plan row, or shows in **Live Status** when you switch tabs; on **Pro**, it shows in **Live Status**). Once you approve the review, the button shows **Opening...** and checkout opening cannot be stopped.
- **Stop after this step (Steps 2–4)** prevents further stages and lets the current stage finish.
- **Exit toolkit / Q** exits immediately while idle, requests cancellation during Steps 0–1 or an Ultra/Pro scan, waits when an Ultra/Pro checkout is opening, or queues exit after the current paid step during Steps 2–4.
- **D** toggles the **Debug** log; **R** uses the selected advanced run mode. A **Next** button is available only for a reviewable checkout outcome in a guided sequence.

Neither Stop nor closing the terminal reverses an existing Google Play transaction. Always verify the real transaction and subscription status directly.

## Command-line diagnostics (Windows)

Use the maintained dashboard for subscription changes. Older CLI and batch scripts are historical compatibility paths and may initiate real charges automatically. Do not use them as the current subscription guide. Local logs may contain sensitive account and purchase information; redact them before sharing.

## Troubleshooting and results

| Problem or result | What to check |
| --- | --- |
| **MuMu / ADB not detected** | Install/start MuMu separately, enable root/ADB, verify the correct connected Android instance and authorization. |
| **Frida setup failure** | Review technical details; Frida **16.5.9** must be compatible with the host and device. |
| **No offers / `offer_query_failed`** | Open Google One and Google Play on the target Android instance and run Step 1 again. |
| **Account not verified / wrong account** | Inspect the active Google Play profile; do not bypass verification. |
| **Checkout submitted; check Google Play** | The tool attempted to submit checkout; it has **not** verified a successful subscription or extension. |
| **`already_subscribed` / `ineligible`** | Stop; do not retry other checkout stages based on unverified extension claims. |
| **Payment/security error (e.g. OR-REH-04)** | Follow Google Account/Payments security instructions. Do not repeatedly retry. |
| **Unicode output error** | Update the repository; the maintained Windows launcher configures Python UTF-8 output for piped status symbols. |

Verify subscription, payment amount, currency and renewal terms under **[Google Play Subscriptions](https://play.google.com/store/account/subscriptions)**. For developer-facing status codes and advanced platform/Frida problems, see [Detailed setup and troubleshooting](docs/DETAILED-GUIDE.md).

**Platform support:** Windows, macOS and Linux have separate launchers. Real macOS/MuMu checkout and Linux rooted-device end-to-end validation remain pending; see the [macOS guide](docs/MACOS-PREVIEW.md) and [Linux guide](docs/LINUX.md).

If the toolkit reports a missing Android app, select **Open Google Play** to open the Google One listing on the device. Install or enable the app in Google Play, open it once, and rerun Step 1. If Play Store is disabled, enable it in Android Settings. If the emulator has no Play Store, use an image with Google Play included.

## Community support and related projects

If you need help installing or using ePlus AI Toolkit, see the [ePlus Telegram support/discussion post](https://t.me/eplus_news/29) to get in touch and exchange troubleshooting tips with the community. You can also [open a GitHub Issue](https://github.com/hoangsvit/google-ai/issues) for reproducible bugs. **Never post passwords, 2FA codes, purchase/offer tokens, full unredacted logs, or payment-card details.** Community support is not an official Google support channel.

**Support the project with Telegram Boosts:** If ePlus AI Toolkit has been helpful and you have Telegram Premium, consider using an available boost to [boost @eplus_news](https://t.me/eplus_news?boost). Your support helps unlock more community features on our Telegram channel. Boosting is entirely optional and does not affect toolkit access, features or support.

**Related community project:** You may also explore [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub) ([browse or share Muse invite codes](https://muse.eplus.dev/)), another ePlus.DEV community project. Muse invite codes are for a **separate service**, are not a substitute for Google AI subscriptions, and do **not** unlock or guarantee Google AI access. Muse code availability and eligibility may vary.

## Repository structure

Active launchers and the Python modules they invoke stay at the repository root. **Use `run-all.ps1` on Windows, `run-macos.sh` on macOS or `run-linux.sh` on Linux.**

| Location | Purpose |
| --- | --- |
| `run-all.ps1` | Windows entrypoint (Textual dashboard and guided CLI) |
| `run-macos.sh`, `ePlus-AI-Toolkit.command`, `macos_runner.py` | macOS launcher and shared native adapter (Steps 0–4; checkout not hardware-validated) |
| `run-linux.sh` | Ubuntu x86_64 launcher (Steps 0–4, rooted USB Android; live-device tests pending) |
| `tui.py`, `tui_core.py`, `ultra0.py`, `setup_env.py`, `device_selector.py`, `query_sku.py` | Active Python runtime and supporting tools; kept in place for compatibility |
| [`tools/windows/`](tools/windows/README.md) | Optional manual Windows setup shortcut; not required for normal launch |
| [`legacy/windows/`](legacy/windows/README.md) | Historical batch shortcuts; some bypass account checks with `--force` and may initiate a **real charge**. Use the maintained launcher instead |
| `scripts/`, `assets/` | Runtime helpers and bundled Android/Frida assets |
| `tests/`, `.github/workflows/`, `docs/` | Offline regression tests, CI and reference documentation |

## Documentation and contributing

- [Documentation hub](docs/README.md)
- [Repository structure and maintenance](docs/PROJECT.md)
- [Dashboard usage & PowerShell CLI](docs/USAGE.md)
- [Ultra one-shot bundle checkout (experimental)](docs/ultra-bundle-checkout.md)
- [Pro trial metadata](docs/PRO-TRIALS.md)
- [Linux installation, prerequisites and limitations](docs/LINUX.md)
- [Billing safety](docs/SAFETY.md)

- [Install guide — GitHub Wiki](https://github.com/hoangsvit/google-ai/wiki/Install)
- [Detailed setup and troubleshooting](docs/DETAILED-GUIDE.md)
- [Original author's stage and batch-file reference](docs/ORIGINAL-STEPS.md)
- [Historical author notes](docs/AUTHOR-NOTES.md)
- [Full disclaimer](DISCLAIMER.md)
- [Security and billing precautions](SECURITY.md)
- [Contributing](CONTRIBUTING.md) · [AI agent guidelines](AGENTS.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

GitHub Actions checks Python, PowerShell, Textual and mocked Frida/Billing behavior **without initiating real Google Play transactions**. Passing CI does not prove hardware compatibility or subscription eligibility.

## Credits

Thank you to the original author, maintainer and everyone who has contributed. See [contributors and credits](CONTRIBUTORS.md) for the full acknowledgements.

The upstream MIT notice is retained in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); that notice does not independently license unrelated new contributions.
