# Using the Textual dashboard (Windows, macOS and Linux) and PowerShell CLI

[Documentation home](README.md) · [Repository README](../README.md) · [Safety](SAFETY.md)

## Use the dashboard (recommended)

The header clock shows the local time and current UTC offset. The **Support** link is at the bottom right.

The **Ultra** progress row highlights the running step. Ultra Steps **1–3** in the dashboard correspond to internal and history Steps **2–4**. **Verified** appears after you confirm the step in Google Play. **Live Status** shows the step name, current activity, and elapsed time. Open **Activity history** to see previous runs.

Choose **Play subscriptions** at the top of the dashboard to open Google Play subscriptions in your browser.

### Start with Check Device & Offers

While idle, the dashboard checks existing ADB connections roughly every five seconds. If Android is not connected, it shows a dismissible notice and checks again; connecting does not by itself unlock paid steps. Monitoring pauses during stages and other dialogs. It only reads `adb devices` (which can start the local ADB server); it does not scan ports, connect devices, or install ADB in the background.

1. In **Settings**, select **Check Device & Offers** to run **Step 1 — Available offers**. Use **Environment** there to run Step 0.
2. Watch the top line of **Live Status** for the latest activity. The stage, elapsed time and result appear below it. **Debug** reveals execution output. A warning after 30 seconds without new output indicates inactivity, **not proof of a hang**.
   The header shows the installed release version or short commit ID next to the toolkit name. Compare a release version with [GitHub Releases](https://github.com/hoangsvit/google-ai/releases). The header also shows the local date, time and UTC offset. The footer groups **Debug**, **Run** and **Quit** on the left. On the right, **Support** has separate Telegram links for **Announcements** and **Group Chat**. At startup, **Settings** compares a checkout on the dev branch with the official dev branch. Other Git checkouts use main as their reference. Tagged release archives are compared with the latest stable release. The check reports available updates or diverged history and leaves local files unchanged. A tagged release shows its version exactly. A checkout on `main` after a release adds the commit ID to the previous stable version, and other untagged checkouts use a `dev-` prefix.
3. Check the account and offer information on the Android screen. A listed offer is **not** a guarantee of eligibility or a successful subscription.
4. In **Ultra**, select `Ultra 30 TB · g1.ai.pro` or `Ultra 20 TB · g1.20tb.v2` in the dropdown and select **Run this step** to run the one-shot bundle checkout (see [Ultra one-shot bundle checkout](ultra-bundle-checkout.md)). For the three-step Plan A workflow, expand **Legacy steps  +**, choose Step 1, 2, or 3, and select **Run this step**. **Check Device & Offers** is optional. Each paid stage checks the device, active Play account and offer before checkout. Use **Choose account** to specify a different profile.

In **Pro**, select **Run this step** beside **Scan and review Pro offers** to check zero-price first phases on the active Google Play account and open the offer review dialog (`All Offers (Default)`, `Exclude 15-Month Offer`, or `Custom Selection`); **Continue** can open one Google Play checkout and requires its own approval. See the [Pro guide](PRO-TRIALS.md).

On Windows, Step 1 is optional for Plan A. Use it to view monthly plans for 30 GB, Gmail add-on and Ultra. After confirming a change in Google Play, use **Check subscription** to check the result.

The **US$2.89/month** in the example is for the initial **30 GB + Gmail Add-on** bundle. During **Step 3**, compare the amount due today with the next renewal price and date shown by Google Play. Plan A requests that the Gmail Add-on be replaced with Ultra and billed at renewal. If Google Play shows an unexpected charge due today, cancel and review the change before confirming.

**Important distinction:** Step 1 does not initiate a purchase, but underlying environment preflight can still install or repair ADB/Frida and change emulator/network settings. **Step 0 — Environment** is a setup/diagnostics stage, not a purchase-free guarantee of zero local side effects.

On Windows, running the check locates ADB or attempts to download official Android SDK Platform-Tools when missing. Installation can fail because of connectivity, permissions or security software. On macOS, install Platform-Tools through the platform's setup instructions; the Windows installer is not used.

Windows users can explicitly choose **Start MuMu** in the disconnected-device popup. CLI users can run `run-all.ps1 -Step 1 -StartMumu` to start a unique existing instance or `run-all.ps1 -Step 1 -MumuInstance 2` to select instance 2. Startup is opt-in; `-NoStartMumu` rejects conflicting startup flags. No VM is created. See [Troubleshooting](TROUBLESHOOTING.md).

The sidebar lists the maintained stages. Android Device / Google Account cards update from observed output; account identifiers are masked. Original-author and maintainer credits link to their GitHub profiles in supported terminals.

**Choose account** appears next to the Account card from startup. It reads the signed-in Android account candidates when clicked. During a stage it is disabled. Choose the matching profile in Google Play and run **Check Device & Offers** to verify the selection.

During Step 1, the Account card keeps the masked account hint for the connected device with a checking status. The current run must verify the active Play account before the account can be used for checkout.

### Remove a Google account from MuMu on Windows

1. Finish any running stage. With only the intended Android device connected over ADB, open **Choose account** and select **Remove account in Android**.
2. In Android settings, select the intended Google account and confirm **Remove account**. Android removes that account and its synced data from the instance. Manage subscriptions separately in Google Play.
3. Return to the dashboard, select **Done managing** and run Step 1 for the Google Play account you intend to use.

From PowerShell, close the dashboard after the current stage finishes. Find the instance's serial with `adb devices` and run `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>`. If ADB is outside the usual locations, set `ADB_PATH` to your existing `adb.exe`.

**Recent history** shows the last six saved events for the selected or verified account, newest first. It records stage starts, results and the user's **Verified in Google Play → Next** action. Private history stays under `logs/stage-history/`, with hashed account filenames. Each paid step verifies the device and account when it runs.
Startup displays the most recently saved history even before account selection. The sidebar uses **↺** for previously attempted steps. Select an account to view its own history. A fresh current-session check is still required. Attempts made before account detection are saved as account unverified.

Before approving checkout, verify that Google Play shows exactly the expected email address. If the checkout account is missing, different or ambiguous, inspect the account in the Google Play checkout screen and repeat the device and offer check.
For devices with multiple signed-in accounts, the Play Store account button can identify the active profile when its accessibility label includes an explicit email. An expanded account list with no active-profile indicator requires manual selection. A checkout-account error refers to the billing screen, and includes instructions to check Play Store and Google One before running Step 1 again.

After **Check Device & Offers** reads the Android device, the **Device** card shows the Android version, SDK level and CPU ABI when available. The ADB serial stays internal for device verification.

### Additional run options

**Run this step** runs only the selected step. If the launcher opens the dashboard in guided mode, **Start sequence** starts at the selected Ultra step.

All checkout stages on the dashboard require **explicit approval per stage**. After a stage reports that it attempted to submit checkout, check the real Google Play subscription and renewal date. The tool cannot independently confirm a successful activation or extension. Only press **Verified in Google Play → Next** if the change has actually been verified. The next stage still requires separate approval. Failed or ambiguous results do not authorize advancing.

| Step | Purpose | Checkout risk |
| --- | --- | --- |
| **0 — Environment** | Diagnose/prepare Android, ADB and Frida | No subscription checkout; local/emulator changes possible |
| **1 — Available offers** | Query offers for the active Google Play account | No subscription checkout; preflight changes possible |
| **2 — Initial** | Subscribe to 30 GB + Gmail Add-on | **May start real checkout** |
| **3 — Add Ultra** | Match an existing 30 GB + Gmail Add-on purchase and replace Gmail Add-on with Ultra | **May start real checkout** |
| **4 — Strip base** | Match an existing 30 GB + Ultra purchase, then remove 30 GB and keep Ultra | **May start real checkout** |

If Google Play already shows the required bundle, select the matching change stage. Plan A can match a purchase completed outside the toolkit through the selected account's Google Play records. Step 4's removal may take effect at renewal.

### Controls, Stop and Exit

While a stage is running, **Check Device & Offers**, Run, Run mode and Step selection are locked so another stage cannot be started. The **Debug** log remains accessible.
During Step 1, the **Check Device & Offers** button displays the elapsed time in seconds.
During Steps 2–4, the running button displays the step and elapsed time until it finishes.
The **Run this step** button in step selection also shows the running step and elapsed seconds.
**Reload** in **Settings** restarts the idle dashboard with the current local code.
In the Windows Plan A dashboard, Steps 1–4 reopen Google Play Store and then Google One before working with the plan. **Check subscription** verifies the resulting purchase without restarting either app. **Live Status** reports when this restart begins. A failed stop command ends the attempt.
The action panel fits its controls, and **Live Status** fills the remaining height. Expanding the step controls keeps them in a scrollable panel.

- **Stop check (Steps 0–1):** requests cancellation of the local process tree. Cancellation can fail if a child process is stuck; inspect technical details.
- **Stop after this step (Steps 2–4)** prevents further stages and lets the current stage finish.
- **Stop scan (Ultra and Pro tabs):** while **Run this step** is scanning offers (read-only, no checkout), ends the scan process tree (on **Ultra**, **Stop scan** replaces **Run this step** in the plan row, or shows in **Live Status** if you switch tabs; on **Pro**, it shows in **Live Status**). After you approve the review, the button changes to **Opening...** and opening checkout cannot be stopped.
- **Exit toolkit / Q** exits immediately while idle, requests cancellation during Steps 0–1 or an Ultra/Pro scan, waits for an Ultra/Pro checkout that is opening, or queues exit after the current paid step during Steps 2–4.
- **D** toggles the **Debug** log. Opening the log jumps to the latest line and follows new output. **R** uses the selected advanced run mode. A **Next** button is available only for a reviewable checkout outcome in a guided sequence.

Neither Stop nor closing the terminal reverses an existing Google Play transaction. Always verify the real transaction and subscription status directly.

Linux users can open the advanced controls with `sh run-linux.sh --step N` for Steps 0–4 or `sh run-linux.sh --sequence` to start with Step 2 selected in guided mode. These commands open the dashboard without running a stage. [Linux setup and command reference](LINUX.md).

## PowerShell CLI (advanced)

The direct CLI is limited to setup and read-only diagnostics. Checkout is available through the maintained dashboard.

### Safe offer check and diagnostics

```powershell
.\run-all.ps1 -Step 1           # List offers; no checkout
.\run-all.ps1 -Step 1 -Debug    # Same check with technical diagnostics
.\run-all.ps1 -Step 0           # Environment diagnostics and setup
.\run-all.ps1 -Cli              # Legacy CLI, default Step 1
```

Local technical logs are stored under `logs/`, while fresh offer and stage reports are under `ultra0-report/`. **Do not share raw logs or full reports** without removing account identifiers and sensitive billing/purchase tokens.

The standalone `setup_env.py` and [`tools/windows/setup-environment.bat`](../tools/windows/setup-environment.bat) remain troubleshooting/repair tools, not mandatory steps before launching the dashboard.

### Checkout through the maintained dashboard

The original direct Pro checkout commands (Steps 2–5 and `-AllStages`) have been retired. Start the toolkit normally and select the Pro or Ultra tab. Review the device, account, current charge and renewal terms before each explicit approval. On Windows, `-Tui -Step 2` opens the corresponding Ultra step without automatically starting checkout.

For read-only diagnostics, use `-Step 1` and optionally `-Serial` with an exact observed ADB device. Historical commands are not supported as a way to obtain or extend a subscription.
