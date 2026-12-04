# Google AI Pro trials and subscriptions

The dashboard's **Google AI Pro** action is independent of Ultra Steps 2–4.

1. Prepare an authorized Android device or MuMu instance using the existing environment guide. Keep Google One open on the intended Play profile.
2. Connect the device and select it using the existing dashboard controls.
3. Open **Google AI Pro**, then choose:
   - **Scan Pro trial metadata** — single existing Pro product (read-only).
   - **Scan all free Pro trials** — queries the known candidate free-trial SKU list and shows observed zero-price first phases (sorted short → long).
   - **Stack trials & open checkout** — after explicit approval, launches a multi-item checkout containing every observed zero-price trial. You must still tap Subscribe yourself in the official Google UI. Confirm Due today is US$0.00. Do not disconnect the network during processing.
   - **Review & subscribe on Android** — opens the official Google One page on the selected device.
   - **Verify subscription on Android** — opens the official Google Play subscriptions page.

The stacking path reuses the toolkit's existing billing bridge and the device already selected in the dashboard. It does not run as a separate .bat or standalone tool.

A zero-price phase is metadata, not proof of eligibility, activation, or the total payable at checkout. The active Play profile is not verified by the read-only engine. Trial periods are not additive; no multi-month entitlement is promised. Check official terms and future charges before subscribing. A result without zero-price phases does not prove ineligibility.

The feature uses the shared dashboard, but real Windows, macOS and Linux device compatibility is not yet verified.

See [installation](INSTALLATION.md) and [safety and billing](SAFETY.md).
