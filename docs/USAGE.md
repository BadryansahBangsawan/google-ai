# Using the Textual dashboard (Windows, macOS and Linux) and PowerShell CLI

[Documentation home](README.md) · [Repository README](../README.md) · [Safety](SAFETY.md)

## Use the dashboard (recommended)

The header clock shows the local time and current UTC offset. The **Support** link is at the bottom right.

The **Ultra** progress row highlights the running step. Ultra Steps **1–3** in the dashboard correspond to CLI and history Steps **2–4**. **Verified** appears after you confirm the step in Google Play. **Live Status** shows the step name, current activity, and elapsed time. Open **Activity history** to see previous runs.

Choose **Play subscriptions** at the top of the dashboard to open Google Play subscriptions in your browser.

### Start with Check Device & Offers

While idle, the dashboard checks existing ADB connections roughly every five seconds. If Android is not connected, it shows a dismissible notice and checks again; connecting does not by itself unlock paid steps. Monitoring pauses during stages and other dialogs. It only reads `adb devices` (which can start the local ADB server); it does not scan ports, connect devices, or install ADB in the background.

1. In **Settings**, select **Check Device & Offers** to run **Step 1 — Available offers**. Use **Environment** there to run Step 0.
2. Watch the top line of **Live Status** for the latest activity. The stage, elapsed time and result appear below it. **Technical details** reveals execution output. A warning after 30 seconds without new output indicates inactivity, **not proof of a hang**.
3. Check the account and offer information on the Android screen. A listed offer is **not** a guarantee of eligibility or a successful subscription.
4. In **Ultra**, choose Step 1, 2, or 3 and select **Run this step**. **Check Device & Offers** is optional. Each paid stage checks the device, active Play account and offer before checkout. Use **Choose account** to specify a different profile.

In **Pro**, select **Check Pro offers** and **Run this step** to read pricing metadata in the same **Live Status** panel. **Step 2 · Stack free trials** (optional) can open one Google Play checkout and requires its own approval; see the [Pro guide](PRO-TRIALS.md).

On Windows, Step 1 is optional for Plan A. Use it to view monthly plans for 30 GB, Gmail add-on and Ultra. After confirming a change in Google Play, use **Check subscription** to check the result.

The **US$2.89/month** in the example is for the initial **30 GB + Gmail Add-on** bundle. During **Step 3**, compare the amount due today with the next renewal price and date shown by Google Play. Plan A requests that the Gmail Add-on be replaced with Ultra and billed at renewal. If Google Play shows an unexpected charge due today, cancel and review the change before confirming.

**Important distinction:** Step 1 does not initiate a purchase, but underlying environment preflight can still install or repair ADB/Frida and change emulator/network settings. **Step 0 — Environment** is a setup/diagnostics stage, not a purchase-free guarantee of zero local side effects.

On Windows, running the check locates ADB or attempts to download official Android SDK Platform-Tools when missing. Installation can fail because of connectivity, permissions or security software. On macOS, install Platform-Tools through the platform's setup instructions; the Windows installer is not used.

Windows users can explicitly choose **Start MuMu** in the disconnected-device popup. CLI users can run `run-all.ps1 -Step 1 -StartMumu` to start a unique existing instance or `run-all.ps1 -Step 1 -MumuInstance 2` to select instance 2. Startup is opt-in; `-NoStartMumu` rejects conflicting startup flags. No VM is created. See [Troubleshooting](TROUBLESHOOTING.md).

The sidebar lists the six stages. Android Device / Google Account cards update from observed output; account identifiers are masked. Original-author and maintainer credits link to their GitHub profiles in supported terminals.

**Choose account** appears next to the Account card from startup. It reads the signed-in Android account candidates when clicked. During a stage it is disabled. Choose the matching profile in Google Play and run **Check Device & Offers** to verify the selection.

During Step 1, the Account card keeps the masked account hint for the connected device with a checking status. The current run must verify the active Play account before the account can be used for checkout.

### Remove a Google account from MuMu on Windows

1. Finish any running stage. With only the intended Android device connected over ADB, open **Choose account** and select **Remove account in Android**.
2. In Android settings, select the intended Google account and confirm **Remove account**. Android removes that account and its synced data from the instance. Manage subscriptions separately in Google Play.
3. Return to the dashboard, select **Done managing** and run Step 1 for the Google Play account you intend to use.

From PowerShell, close the dashboard after the current stage finishes. Find the instance's serial with `adb devices` and run `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>`. If ADB is outside the usual locations, set `ADB_PATH` to your existing `adb.exe`.

**Recent history** shows the last six saved events for the selected or verified account, newest first. It records stage starts, results and the user's **Verified in Google Play → Next** action. Private history stays under `logs/stage-history/`, with hashed account filenames. Each paid step verifies the device and account when it runs.
Startup displays the most recently saved history even before account selection. The sidebar uses **↺** for previously attempted steps. Select an account to view its own history. A fresh current-session check is still required. Attempts made before account detection are saved as account unverified.

Before automatically tapping Subscribe, the toolkit requires the checkout screen to show exactly the expected email address. If the checkout account is missing, different or ambiguous, inspect the account in the Google Play checkout screen and repeat the device and offer check.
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

While a stage is running, **Check Device & Offers**, Run, Run mode and Step selection are locked so another stage cannot be started. Help and technical details remain accessible.
During Step 1, the **Check Device & Offers** button displays the elapsed time in seconds.
During Steps 2–4, the running button displays the step and elapsed time until it finishes.
The **Run this step** button in step selection also shows the running step and elapsed seconds.
**Reload toolkit** restarts the idle dashboard with the current local code.
In the Windows Plan A dashboard, Steps 1–4 reopen Google Play Store and then Google One before working with the plan. **Check subscription** verifies the resulting purchase without restarting either app. **Live Status** reports when this restart begins. A failed stop command ends the attempt.
The action panel fits its controls, and **Live Status** fills the remaining height. Expanding the step controls keeps them in a scrollable panel.

- **Stop check (Steps 0–1):** requests cancellation of the local process tree. Cancellation can fail if a child process is stuck; inspect technical details.
- **Stop after this step (Steps 2–4)** prevents further stages and lets the current stage finish.
- **Exit toolkit / Q** exits immediately while idle, requests cancellation during Steps 0–1, or queues exit after the current paid step during Steps 2–4.
- **D** toggles technical details. Opening the log jumps to the latest line and follows new output. **R** uses the selected advanced run mode. A **Next** button is available only for a reviewable checkout outcome in a guided sequence.

Neither Stop nor closing the terminal reverses an existing Google Play transaction. Always verify the real transaction and subscription status directly.

Linux users can open the advanced controls with `sh run-linux.sh --step N` for Steps 0–4 or `sh run-linux.sh --sequence` to start with Step 2 selected in guided mode. These commands open the dashboard without running a stage. [Linux setup and command reference](LINUX.md).

## PowerShell CLI (advanced)

The dashboard and the CLI reuse the same PowerShell/Python engine. Explicit command arguments bypass the TUI.

### Safe offer check and diagnostics

```powershell
.\run-all.ps1 -Step 1           # List offers; no checkout
.\run-all.ps1 -Step 1 -Debug    # Same check with technical diagnostics
.\run-all.ps1 -Step 0           # Environment diagnostics and setup
.\run-all.ps1 -Cli              # Legacy CLI, default Step 1
```

Local technical logs are stored under `logs/`, while fresh offer and stage reports are under `ultra0-report/`. **Do not share raw logs or full reports** without removing account identifiers and sensitive billing/purchase tokens.

The standalone `setup_env.py` and [`tools/windows/setup-environment.bat`](../tools/windows/setup-environment.bat) remain troubleshooting/repair tools, not mandatory steps before launching the dashboard.

### Checkout commands — may charge money

```powershell
.\run-all.ps1 -Step 2
.\run-all.ps1 -Step 3
.\run-all.ps1 -Step 4
.\run-all.ps1 -Step 5
```

**Unlike the TUI, explicitly selected CLI Steps 2–4 do not require a second typed PowerShell approval. CLI Step 5 requires separate numbered confirmation.** The original Python engine may automatically press Subscribe after checking the Google Play screen. Do not execute these commands unless you intend to initiate a potentially billable operation and have reviewed its terms.

To use the original **CLI** guided sequence:

```powershell
.\run-all.ps1 -AllStages
.\run-all.ps1 -AllStages -StartStep 3
```

The CLI performs its environment/offer checks and then proceeds through the original subscription stages, requesting numbered approvals between potentially billable operations (**1 = Continue, 2 = End run, 0 = Stop**). This differs from **Start at Step 2** on the TUI, which begins its guided sequence at Step 2. Starting the CLI sequence at Step 3 must only follow independent verification of an existing plan; it does not prove any prior extension succeeded.

Optional parameters:

```powershell
.\run-all.ps1 -Step 1 -Serial emulator-5554
.\run-all.ps1 -AllStages -Email "account@gmail.com"
```

Only use a `-Serial` observed through ADB. `-Email` constrains the account expected by the checks. `-Force` is retained as a legacy flag but is rejected for paid stages. A verified matching Play account is required. Direct CLI Step 5 also requires a separate confirmation.
