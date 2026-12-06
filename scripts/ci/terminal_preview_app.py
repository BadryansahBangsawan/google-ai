#!/usr/bin/env python3
"""Render real TUI screens with synthetic, non-transactional fixture states."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tui import GoogleAITUI, ProOfferReview, Approval  # noqa: E402
from ultra_checkout import ULTRA, ULTRA_LABELS, review_text  # noqa: E402
from rich.markup import escape  # noqa: E402
from tui_core import Outcome  # noqa: E402
from device_diagnostics import ConnectionStatus  # noqa: E402
from textual.widgets import Button, Select, SelectionList, Static  # noqa: E402

SCENARIOS = {"startup", "disconnected", "offer_found", "step_picker", "approval", "review",
             "linux_startup", "linux_step_picker", "sku_offers", "sku_missing",
             "sku_extra_steps",
             "environment_ready", "adb_missing", "account_picker", "offer_error", "offer_running", "approval_3", "approval_4", "review_3", "review_4", "retry_3", "account_unverified", "approval_2", "direct_step_picker",
             "pro_startup", "pro_review_all", "pro_review_exclude15", "pro_review_custom",
             "ultra_20tb", "ultra_review"}
scenario = os.environ.get("PREVIEW_SCENARIO", "")
if scenario not in SCENARIOS:
    raise SystemExit("Invalid preview scenario")


class PreviewApp(GoogleAITUI):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Synthetic states; never invoke real Android/Google Play operations.
        # Linux scenarios explicitly activate the native Linux UI path.
        self.linux_mode = scenario.startswith("linux_")
        self.macos_mode = False
        self.native_mode = self.linux_mode
        self.windows_mode = not self.native_mode

    def _poll_connection(self, startup=False):
        pass  # Never probe host devices from a screenshot run.

    def run_stage(self, step):
        raise RuntimeError("Real stages are disabled in terminal previews")

    def _start(self, step, sequence, **kwargs):
        raise RuntimeError("Real operations are disabled in terminal previews")

    def run_pro_stack(self, *args, **kwargs):
        raise RuntimeError("Real Pro operations are disabled in terminal previews")

    def run_ultra_checkout(self, *args, **kwargs):
        raise RuntimeError("Real Ultra checkout is disabled in terminal previews")

    def _legacy_ultra(self):
        self._show_group("ultra")
        if not self.advanced_visible:
            self.advanced_pressed()

    def _save_history(self, account, step, status):
        pass  # Do not persist fixture accounts or history.

    def _account_runtime_value(self, *args, **kwargs):
        raise RuntimeError("Real account lookups are disabled in terminal previews")

    def _preview_ready(self):
        self._legacy_ultra()
        self._checked_device = "emulator-5554"
        self._connection_state = ConnectionStatus("connected", ("emulator-5554",))
        self._selected_account = self._verified_account = "preview.one@example.invalid"
        self._offer_ready_account = self._verified_account
        self._offer_ready_device = self._checked_device
        self._offer_check_ready = True
        self.query_one("#device", Static).update("Device  •  Android connected (ADB)")
        self.query_one("#account", Static).update("Account  •  p***@example.invalid (SIMULATED)")
        self._set_workflow(0, "done")
        self._set_workflow(1, "done")

    def on_mount(self):
        super().on_mount()
        self.set_timer(0.5, self.prepare_scenario)

    def prepare_scenario(self):
        if scenario in {"startup", "linux_startup", "pro_startup"}:
            return
        if scenario in {"ultra_20tb", "ultra_review"}:
            self._show_group("ultra")
            if scenario == "ultra_20tb":
                sku = next(sku for sku, label in ULTRA_LABELS.items() if label == "20 TB")
                self.query_one("#ultra_product", Select).value = sku
            else:
                self._set_ultra_state("Review")
                rows = [{"product": ULTRA, "offer": "fixture-monthly", "phases": [
                    {"micros": 199990000, "formatted": "$199.99", "currency": "USD", "period": "P1M"}]}]
                self.push_screen(Approval("Review Ultra checkout (paid)",
                                          escape(review_text(rows, "p***@example.invalid"))))
            return
        if scenario.startswith("pro_review_"):
            # Use the actual read-only modal with synthetic observations only.
            self._show_group("pro")
            self._set_pro_state("Review")
            trials = [
                {"product": "g1.2tb.ai.12months_eft", "label": "12 months"},
                {"product": "g1.2tb.ai.15months_eft", "label": "15 months"},
                {"product": "g1.2tb.ai.18months_eft", "label": "18 months"},
            ]
            screen = ProOfferReview(trials)

            def configure():
                mode = scenario.removeprefix("pro_review_")
                screen.query_one("#pro_review_mode", Select).value = mode
                if mode == "custom":
                    screen.query_one("#pro_review_custom", SelectionList).deselect(1)
                    screen.query_one("#pro_review_custom", SelectionList).deselect(2)

            self.push_screen(screen)
            screen.call_after_refresh(configure)
            return
        if scenario == "environment_ready":
            self._connection_polled(ConnectionStatus("connected", ("emulator-5554",)))
            self._finished(0, Outcome("environment_ok", "Environment ready (SIMULATED)",
                                      "Android environment checked. Run Step 1 next."), {})
            return
        if scenario == "adb_missing":
            self._connection_polled(ConnectionStatus("missing_adb"))
            return
        if scenario == "account_picker":
            self._account_candidates_loaded(["preview.one@example.invalid",
                                             "preview.two@example.invalid"], "emulator-5554")
            return
        if scenario == "offer_error":
            self._finished(1, Outcome("tool_error", "Offer check failed (SIMULATED)",
                                      "Check Android connection and retry Step 1."), {})
            return
        if scenario == "account_unverified":
            self._finished(1, Outcome("listed", "Offers loaded", "Review offers."), {
                "offers": [{"product": "g1.2tb.ai.subs_variant", "id": "12months-eft",
                            "micros": "0", "period": "P1Y"}],
            })
            return
        if scenario == "offer_running":
            # UI-only snapshot; do not call _start or launch a worker.
            self.busy = True
            self.current_step = 1
            self._set_workflow(1, "running")
            self._set_status("Checking device and offers (SIMULATED)")
            self.query_one("#quickstart", Button).label = "Checking offers… 4s"
            self.query_one("#quickstart", Button).disabled = True
            self.query_one("#stop", Button).display = True
            self.query_one("#stop", Button).disabled = False
            return
        if scenario.startswith("approval_"):
            step = int(scenario.rsplit("_", 1)[1])
            self._preview_ready()
            self._confirm_stage(step, False)
            return
        if scenario.startswith("review_"):
            step = int(scenario.rsplit("_", 1)[1])
            self._preview_ready()
            self.current_step = step
            self.sequence = step == 3
            self._finished(step, Outcome("checkout_requested", f"Step {step} submitted (SIMULATED)",
                                         "Review the actual subscription in Google Play.", True), {})
            return
        if scenario == "retry_3":
            self._preview_ready()
            self.current_step = 3
            self._last_outcome = Outcome("tool_error", "Synthetic previous failure", "Review Google Play.")
            self._confirm_stage(3, False)
            return
        if scenario == "direct_step_picker":
            # Direct step selection without a prior catalogue scan.
            self._legacy_ultra()
            self.query_one("#step", Select).value = 3
            self._update_run_mode()
            # Display the step hint in the same screenshot as Run.
            self.call_after_refresh(lambda: self._reveal_step_control("#mode_hint"))
            return
        if scenario in ("sku_offers", "sku_missing", "sku_extra_steps"):
            offers = [
                {"product": sku, "id": "", "base_plan": "monthly",
                 "micros": price, "period": "P1M", "currency": "USD"}
                for sku, price in (("g1.30gb", "1000000"), ("g1.workspace_addon", "2000000"),
                                   ("g1.ai.pro", "199990000"))
            ]
            if scenario == "sku_missing":
                offers = []
            self._offer_report = {"status": "listed" if offers else "offer_query_failed", "offers": offers}
            self.query_one("#offer_view").styles.height = 24
            self._render_offer_catalog()
            self._set_status("Step 1 complete (SIMULATED)")
            self._set_activity("Review the Plan A monthly plans below.")
            self.query_one("#status_panel").scroll_end(animate=False)
            return
        if scenario == "disconnected":
            self._connection_polled(ConnectionStatus("disconnected"))
        elif scenario == "offer_found":
            # The synthetic successful check needs the same device identity
            # that the real Step 1 status output supplies.
            self._received("Device emulator-5554")
            self._verified_account = "preview@example.invalid"
            self._finished(1, Outcome("listed", "Offers loaded", "Review offers"), {
                "status": "listed", "detected_play_account": "preview@example.invalid",
                "offers": [{"id": "12months-eft", "micros": "0", "period": "P1Y"}],
            })
        elif scenario in {"step_picker", "linux_step_picker"}:
            self._show_group("ultra")
        elif scenario == "approval":
            self._preview_ready()
            self._confirm_stage(2, True)
        elif scenario == "review":
            self._legacy_ultra()
            self._offer_check_ready = True
            self.sequence = True
            self.current_step = 2
            self._finished(2, Outcome("checkout_requested", "Checkout submitted - not yet verified",
                                     "Check Google Play subscriptions and renewal date.", True), {})


if __name__ == "__main__":
    with TemporaryDirectory(prefix="eplus-terminal-preview-") as directory:
        PreviewApp(repo=Path(directory), initial_tab="pro" if scenario == "pro_startup" else "settings").run()
