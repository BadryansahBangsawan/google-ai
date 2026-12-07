# Google AI Pro trials and subscriptions

The dashboard has **Settings**, **Ultra** and **Pro** tabs.

1. Prepare an authorized Android device or MuMu instance using the existing environment guide. Keep Google One open on the intended Play profile.
2. Connect the device and select it using the existing dashboard controls.
3. To inspect the 19 Pro product IDs read-only in batches, run the diagnostic `pro_trials.py` CLI (**Live Status** / console output shows observed zero-price introductory periods shortest-to-longest with subsequent billing phases).
4. Optional, **can lead to real charges**: on the dashboard **Pro** tab (**Scan and review Pro offers**), select **Run this step** to combine every zero-price first phase into ONE Google Play checkout (`pro_trial_stack.py`). The toolkit first closes Google One and Google Pay if they are open (they are only stopped, never cleared), then reads the account active in Google Play (no prior offer check is needed; a different account than the one you chose is refused), then scans with that device and account verified (no checkout; **Stop scan** in **Live Status** ends this scan), then shows the observed offers in a separate approval dialog (`All Offers (Default)`, `Exclude 15-Month Offer`, or `Custom Selection`). Only after **Continue** does the button switch to **Opening...** while it re-queries and opens one checkout on Android (this part cannot be stopped, and **Q** waits for it to finish); if the offers changed since you reviewed them, nothing opens. The toolkit never taps Subscribe: review the items, amount due today, renewal prices and dates in Google Play, then confirm yourself (Google Play may ask twice) and keep the network connected while it processes. Each offer renews separately, so cancel the ones you do not want in Google Play before they end. The account must have no active Google One subscription; this requirement comes from the flow author's notes and is not checked by the toolkit.
5. Use Google One or Google Play on Android to check eligibility, subscribe, or verify an existing subscription. The toolkit does not confirm a purchase: after an interruption the outcome is unknown until you verify it in Google Play.

A zero-price phase is metadata, not proof of eligibility, activation, or the total payable at checkout. The active Play profile is not verified by the read-only engine. Trial periods are not additive; no multi-month entitlement is promised, and stacking several offers is not a guarantee of any total duration. The stacking flow was written for Windows with a rooted emulator and has not been verified on real devices by this project. Check official terms and future charges before subscribing. A result without zero-price phases does not prove ineligibility.

The feature uses the shared dashboard, but real Windows, macOS and Linux device compatibility is not yet verified.

See [installation](INSTALLATION.md) and [safety and billing](SAFETY.md).
