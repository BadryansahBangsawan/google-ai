"""Interactive Textual frontend for ePlus AI Toolkit (Windows, macOS and Linux).

UI-only orchestration: the original run-all.ps1 and ultra0.py still own all
Android, Frida, Google Play, payment and account validation. The TUI never
declares an activated subscription from launchBillingFlow or a Subscribe tap.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import signal
from collections import deque
from datetime import datetime
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from rich.markup import escape
from textual import on, work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Link, RichLog, Select, SelectionList, Static

from offer_discovery import parse_step1, offer_details
from tui_core import STAGES, Outcome, UpdateStatus, check_toolkit_update, toolkit_build, \
    command_for_step, mask_email, account_picker_options, redact_diagnostic, \
    needs_setup, outcome_for_stage, read_fresh_report, cli_issue_outcome, \
    readable_issue_line, report_summary, safe_launch_diagnostic, validate_step, \
    offer_list_state, pro_scan_is_partial, parse_pro_stack_scan, filter_pro_offer_review, PRO_15_MONTH_PRODUCT, PRO_STACK_LAUNCHED_MARKER, PRO_STACK_CHANGED_MARKER
from device_diagnostics import (
    ConnectionDiagnosis, ConnectionStatus, inspect_connection, locate_adb, open_google_one_listing, poll_connection,
)
from stage_history import latest_history, read_history, record_history
from ultra_checkout import parse_scan, approval_digest, review_text, LAUNCHED, CHANGED, ULTRA, ULTRA_LABELS, AFTER_LAUNCH

STEP_TITLES = ("Environment", "Available offers", "30 GB + Gmail Add-on", "Add Ultra", "Remove 30 GB")


def kill_process_tree(child) -> None:
    """Terminate a read-only child process and its descendants.

    Falls back to killing the direct child if the tree kill fails or hangs.
    """
    if child.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"],
                           capture_output=True, text=True, timeout=8, check=False)
        else:
            os.killpg(child.pid, signal.SIGTERM)
    finally:
        if child.poll() is None:
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                child.kill()


def run_child(command, *, timeout, cancellable=False, on_start=None, **kwargs):
    """Run like ``subprocess.run(capture_output=True)`` and return a CompletedProcess.

    A ``cancellable`` (read-only) child gets its own process group, and
    ``on_start`` receives the process so Stop can end its tree; it receives
    None when the child has finished. Checkout children are never cancellable.
    """
    group = {}
    if cancellable:
        group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
                 else {"start_new_session": True})
    child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace",
                             **group, **kwargs)
    try:
        if on_start:
            on_start(child)
        try:
            stdout, stderr = child.communicate(timeout=timeout if cancellable else None)
        except subprocess.TimeoutExpired:
            if cancellable:
                try:
                    kill_process_tree(child)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            if child.poll() is None:
                child.kill()
            child.communicate()
            raise
    finally:
        if on_start:
            on_start(None)
    return subprocess.CompletedProcess(command, child.returncode, stdout, stderr)


class LocalClock(Static):
    """Display the host's local date, time and current UTC offset."""

    def on_mount(self) -> None:
        self.update_time()
        self.set_interval(1, self.update_time)

    def update_time(self) -> None:
        local_time = datetime.now().astimezone()
        offset = local_time.strftime("%z")
        self.update(f"{local_time:%d/%m/%Y %H:%M:%S} UTC{offset[:3]}:{offset[3:]}")


class DashboardHeader(Horizontal):
    def __init__(self, title: str) -> None:
        super().__init__()
        self.display_title = title

    def compose(self) -> ComposeResult:
        with Horizontal(id="dashboard_info"):
            yield Static(self.display_title, id="dashboard_title")
            yield LocalClock(id="local_clock")
        yield Link("Play subscriptions", url="https://play.google.com/store/account/subscriptions",
                   tooltip="Open Google Play subscriptions in your browser", id="play_subscriptions")


class TechnicalLog(RichLog):
    """Keep the latest technical output visible when a hidden log is revealed."""

    def on_resize(self, event) -> None:
        # RichLog may defer writes while display:none; its first visible resize
        # flushes those writes and finally gives the log a real scroll range.
        super().on_resize(event)
        if self.display:
            self.scroll_end(animate=False, immediate=True, x_axis=False)


class Approval(ModalScreen[bool]):
    """Clickable approval without long typed phrases."""

    CSS = """
    Approval { align: center middle; background: #070d19 75%; }
    #approval_card {
        width: 66; max-width: 92%; height: auto; max-height: 95%;
        padding: 1 3; background: #15243a; border: round #3d6383;
    }
    #approval_title { text-style: bold; color: #ebf5ff; margin-bottom: 1; }
    #approval_scroll { height: auto; max-height: 50vh; min-height: 0; overflow-y: auto; }
    #approval_message { color: #c9d8e8; margin-bottom: 1; }
    #approval_actions { height: 3; min-height: 3; align-horizontal: right; }
    #approval_actions Button { margin-left: 1; }
    """

    def __init__(self, title: str, message: str) -> None:
        super().__init__()
        self.title_text, self.message_text = title, message

    def compose(self) -> ComposeResult:
        with Vertical(id="approval_card"):
            yield Static(self.title_text, id="approval_title")
            with VerticalScroll(id="approval_scroll", can_focus=True):
                yield Static(self.message_text, id="approval_message")
            with Horizontal(id="approval_actions"):
                yield Button("Cancel", id="cancel")
                yield Button("Continue", id="approve", variant="warning")

    @on(Button.Pressed, "#approval_actions Button")
    def approve(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "approve")


class ProOfferReview(ModalScreen[list[str] | None]):
    """Review observed offers and handle Continue or Cancel."""

    BINDINGS = [("escape", "cancel_review", "Cancel")]

    CSS = """
    ProOfferReview { align: center middle; }
    #pro_review_card { width: 76; max-width: 95%; height: 95%; max-height: 28;
                       padding: 0 2; border: round #557287; background: #15243a; }
    #pro_review_scroll { height: 1fr; min-height: 2; }
    #pro_review_custom { height: 8; }
    #pro_review_warning { color: #f2bd66; height: auto; }
    #pro_review_rows { height: auto; }
    #pro_review_count { height: 1; }
    #pro_review_footer { height: auto; }
    #pro_review_actions { height: 3; }
    #pro_review_actions Button { width: 1fr; }
    """

    def __init__(self, trials: list[dict], *, partial: bool = False) -> None:
        super().__init__()
        self.trials = trials
        self.partial = partial

    def compose(self) -> ComposeResult:
        with Vertical(id="pro_review_card"):
            yield Static("Offer Selection", classes="section")
            yield Select([("All Offers (Default)", "all"),
                          ("Exclude 15-Month Offer", "exclude15"),
                          ("Custom Selection", "custom")],
                         value="all", allow_blank=False, id="pro_review_mode")
            yield Static("", id="pro_review_warning")
            yield Static("", id="pro_review_count", markup=False)
            with VerticalScroll(id="pro_review_scroll"):
                yield SelectionList(*[(item["product"], i, True)
                                      for i, item in enumerate(self.trials)],
                                    id="pro_review_custom")
                yield Static("", id="pro_review_rows", markup=False)
            yield Static("Continue requests an Android checkout; eligibility and launch are not guaranteed.", id="pro_review_footer")
            with Horizontal(id="pro_review_actions"):
                yield Button("Cancel", id="pro_review_cancel")
                yield Button("Continue", id="pro_review_continue", variant="primary")

    def on_mount(self) -> None:
        self._refresh_review()

    @on(Select.Changed, "#pro_review_mode")
    def review_mode_changed(self) -> None:
        self._refresh_review()

    @on(SelectionList.SelectedChanged, "#pro_review_custom")
    def review_selection_changed(self) -> None:
        self._refresh_review()

    def _refresh_review(self) -> None:
        mode = self.query_one("#pro_review_mode", Select).value
        choices = self.query_one("#pro_review_custom", SelectionList)
        choices.display = mode == "custom"
        rows = filter_pro_offer_review(self.trials, mode, choices.selected)
        self.query_one("#pro_review_count", Static).update(f"{len(rows)} observed offer(s) shown.")
        self.query_one("#pro_review_continue", Button).disabled = not rows
        self.query_one("#pro_review_rows", Static).update("\n".join(
            f"{item['label']}  |  {item['product']}" for item in rows) or "No offers selected.")
        warning = ("Community reports possible Antigravity limits for the 15-month trial; "
                   "not confirmed by Google. " if any(item["product"] == PRO_15_MONTH_PRODUCT for item in rows) else "")
        self.query_one("#pro_review_warning", Static).update(
            ("Partial scan. All Offers includes only offers observed in this scan. " if self.partial else "")
            + warning + "Antigravity compatibility is not guaranteed.")

    @on(Button.Pressed, "#pro_review_continue")
    def continue_review(self) -> None:
        if self.query_one("#pro_review_continue", Button).disabled:
            return
        mode = self.query_one("#pro_review_mode", Select).value
        choices = self.query_one("#pro_review_custom", SelectionList)
        rows = filter_pro_offer_review(self.trials, mode, choices.selected)
        products = [item["product"] for item in rows]
        self.dismiss(products if products else None)

    @on(Button.Pressed, "#pro_review_cancel")
    def cancel_pressed(self) -> None:
        self.action_cancel_review()

    def action_cancel_review(self) -> None:
        self.dismiss(None)


class SetupNotice(ModalScreen[None]):
    CSS = """
    SetupNotice { align: center middle; }
    #notice_card { width: 64; max-width: 94%; height: auto; max-height: 90%;
                   padding: 1 2; background: #15243a; border: round #d6a34f; }
    #notice_scroll { height: auto; max-height: 1fr; }
    #notice_close { width: 100%; }
    """

    def __init__(self, title: str, instruction: str, *, close_label: str = "Got it") -> None:
        super().__init__()
        self.notice_title, self.instruction = title, instruction
        self.close_label = close_label

    def compose(self) -> ComposeResult:
        with Vertical(id="notice_card"):
            with VerticalScroll(id="notice_scroll"):
                yield Static(self.notice_title, classes="section")
                yield Static(self.instruction)
            yield Button(self.close_label, id="notice_close", variant="primary")

    @on(Button.Pressed, "#notice_close")
    def close_notice(self) -> None:
        self.dismiss(None)


class MissingAppNotice(SetupNotice):
    CSS = SetupNotice.CSS + """
    MissingAppNotice { align: center middle; }
    #app_notice_actions { height: 3; }
    #app_notice_actions Button { width: 1fr; min-width: 0; }
    """

    def __init__(self, title: str, instruction: str, serial: str) -> None:
        super().__init__(title, instruction)
        self.serial = serial

    def compose(self) -> ComposeResult:
        with Vertical(id="notice_card"):
            with VerticalScroll(id="notice_scroll"):
                yield Static(self.notice_title, classes="section")
                yield Static(self.instruction, id="app_notice_instruction")
            with Horizontal(id="app_notice_actions"):
                yield Button("Got it", id="notice_close")
                yield Button("Open Google Play", id="open_google_play", variant="primary")

    @on(Button.Pressed, "#open_google_play")
    def open_play_pressed(self) -> None:
        button = self.query_one("#open_google_play", Button)
        if button.disabled:
            return
        button.disabled = True
        self.query_one("#notice_close", Button).disabled = True
        self.query_one("#app_notice_instruction", Static).update("Opening the Google One page on Android…")
        self.open_listing()

    @work(thread=True, exclusive=True, group="google-play-listing")
    def open_listing(self) -> None:
        outcome = open_google_one_listing(self.serial)
        try:
            self.app.call_from_thread(self.show_listing_result, outcome)
        except RuntimeError:
            pass  # The dashboard was closed while ADB was running.

    def show_listing_result(self, outcome: str) -> None:
        if not self.is_mounted:
            return
        guidance = {
            "opened": "Switch to Android and install or enable Google One in Google Play. "
                      "Open Google One once, then return here and run Check Device & Offers.",
            "missing_adb": "ADB was not found. Reconnect Android or set ADB_PATH to an existing adb executable.",
            "device_offline": "Reconnect the Android device, then try Open Google Play again.",
            "multiple_devices": "Leave only the intended Android device connected over ADB, then try again.",
            "store_unavailable": "Google Play is missing or disabled. Enable it in Android Settings, "
                                 "or use an Android image that includes Google Play.",
        }.get(outcome, "Could not open the listing. Open Google Play on Android and search for Google One.")
        self.query_one("#app_notice_instruction", Static).update(guidance)
        self.query_one("#open_google_play", Button).disabled = outcome == "opened"
        self.query_one("#notice_close", Button).disabled = False


class AccountPicker(ModalScreen[str | None]):
    """Choose a target from Android account candidates, not a billing identity."""
    CSS = """
    AccountPicker { align: center middle; background: #071526 80%; }
    #account_picker { width: 64; max-width: 94%; height: auto; padding: 1 2;
                      background: #15243a; border: round #3d6383; }
    #account_choice { width: 100%; }
    #account_remove { width: 100%; margin-top: 1; }
    #account_picker_actions { height: 3; margin-top: 1; }
    #account_picker_actions Button { width: 1fr; }
    """
    REMOVE = "remove"

    def __init__(self, options: list[tuple[str, str]], *, has_hidden_accounts: bool = False,
                 can_remove: bool = False) -> None:
        super().__init__()
        self.options = options
        self.has_hidden_accounts = has_hidden_accounts
        self.can_remove = can_remove

    def compose(self) -> ComposeResult:
        with Vertical(id="account_picker"):
            yield Static("Google accounts on this device", classes="section")
            if self.options:
                yield Static("Select the matching profile in Google Play and run Check Device & Offers to verify.")
                if self.has_hidden_accounts:
                    yield Static("Some account hints are indistinguishable.")
                yield Select(self.options, value=self.options[0][1], allow_blank=False, id="account_choice")
            else:
                yield Static("No accounts are available to select. You can remove an account in Android settings.")
            if self.can_remove:
                yield Button("Remove account in Android", id="account_remove")
            with Horizontal(id="account_picker_actions"):
                yield Button("Close", id="account_cancel")
                if self.options:
                    yield Button("Use selected account", id="account_accept", variant="primary")

    @on(Button.Pressed, "#account_remove")
    def remove_pressed(self) -> None:
        if self.can_remove:
            self.dismiss(self.REMOVE)

    @on(Button.Pressed, "#account_picker_actions Button")
    def choose(self, event: Button.Pressed) -> None:
        if event.button.id != "account_accept":
            self.dismiss(None)
            return
        value = self.query_one("#account_choice", Select).value
        self.dismiss(value if any(value == account for _, account in self.options) else None)


class ConnectionNotice(SetupNotice):
    """Dismissible warning for a missing Android connection."""
    CSS = SetupNotice.CSS + """
    ConnectionNotice { align: center middle; background: #081424 75%; }
    #connection_actions { height: auto; margin-top: 1; }
    #connection_actions Button { width: 1fr; min-width: 0; }
    #connection_start_mumu, #connection_retry { margin-right: 1; }
    ConnectionNotice.narrow #connection_actions { layout: vertical; margin-top: 0; }
    ConnectionNotice.narrow #connection_actions Button {
        width: 100%; height: 1; margin: 1 0 0 0; border: none;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="notice_card"):
            with VerticalScroll(id="notice_scroll"):
                yield Static(self.notice_title, classes="section")
                yield Static(self.instruction, id="connection_instruction")
            with Horizontal(id="connection_actions"):
                if sys.platform == "win32":
                    yield Button("Start MuMu", id="connection_start_mumu", variant="success")
                yield Button("Retry connection", id="connection_retry", variant="primary")
                yield Button("Got it", id="notice_close")

    def on_mount(self) -> None:
        self._retry_started: float | None = None
        self.set_interval(1, self._update_retry_time)

    def on_resize(self, event) -> None:
        # Allow room for the longest label and equal-width buttons inside the card.
        self.set_class(event.size.width < 68, "narrow")

    def _update_retry_time(self) -> None:
        if self._retry_started is not None:
            elapsed = int(time.monotonic() - self._retry_started)
            self.query_one("#connection_retry", Button).label = f"Retrying… {elapsed}s"

    @on(Button.Pressed, "#connection_start_mumu")
    def start_mumu(self) -> None:
        if self._retry_started is not None or self.app.busy:
            return
        self._retry_started = time.monotonic()
        self.app._invalidate_connection_polls()
        self.query_one("#connection_start_mumu", Button).disabled = True
        self.query_one("#connection_retry", Button).disabled = True
        self.query_one("#notice_close", Button).disabled = True
        self.query_one("#connection_instruction", Static).update("Starting an existing MuMu instance…")
        self._start_mumu_worker()

    @work(thread=True, exclusive=True, group="connection-retry")
    def _start_mumu_worker(self) -> None:
        result = ConnectionStatus("adb_error")
        message = "MuMu startup could not complete. Open MuMu manually and check ADB."
        try:
            from device_diagnostics import locate_adb
            from mumu_remote import MuMuError, connect_existing_instance
            try:
                adb = locate_adb()
                if not adb:
                    raise MuMuError("ADB not found. Run the environment setup first.")
                result, message = connect_existing_instance(adb, poll_connection), ""
            except MuMuError as error:
                message = str(error)
        except Exception:
            # Even missing imports or unexpected worker errors must restore controls.
            pass
        finally:
            try:
                self.app.call_from_thread(self._retry_finished, result, message)
            except RuntimeError:
                pass  # The app has exited.

    @on(Button.Pressed, "#connection_retry")
    def retry_connection(self) -> None:
        if self._retry_started is not None or self.app.busy:
            return
        self._retry_started = time.monotonic()
        self.app._invalidate_connection_polls()
        if self.query("#connection_start_mumu"):
            self.query_one("#connection_start_mumu", Button).disabled = True
        self.query_one("#connection_retry", Button).disabled = True
        self.query_one("#notice_close", Button).disabled = True
        self._update_retry_time()
        self._retry_connection_worker()

    @work(thread=True, exclusive=True, group="connection-retry")
    def _retry_connection_worker(self) -> None:
        try:
            if sys.platform == "win32":
                from device_diagnostics import locate_adb
                from setup_env import connect_emulator
                adb = locate_adb()
                if adb:
                    connect_emulator(adb, quiet=True)
            result = poll_connection()
        except Exception:
            result = ConnectionStatus("adb_error")
        self.app.call_from_thread(self._retry_finished, result)

    def _retry_finished(self, result: ConnectionStatus, message: str = "") -> None:
        if not self.is_mounted:
            return
        self._retry_started = None
        if self.query("#connection_start_mumu"):
            self.query_one("#connection_start_mumu", Button).disabled = False
        self.query_one("#connection_retry", Button).disabled = False
        self.query_one("#connection_retry", Button).label = "Retry connection"
        self.query_one("#notice_close", Button).disabled = False
        if result.state == "connected":
            self.app._connection_polled(result)
        else:
            if getattr(self.app, "linux_mode", False):
                guidance = ("Still unable to connect. Unlock the Android phone, check USB "
                            "debugging and Linux USB permissions, then press Retry connection.")
            elif getattr(self.app, "macos_mode", False):
                guidance = ("Still unable to connect. Check the Android device or emulator, "
                            "approve ADB debugging and press Retry connection.")
            else:
                guidance = ("Still unable to connect. Close and reopen MuMu, wait for Android "
                            "to boot, enable ADB debugging, then press Retry connection.")
            self.query_one("#connection_instruction", Static).update(message or guidance)


def is_macos_platform() -> bool:
    return sys.platform == "darwin"


class GoogleAITUI(App[None]):
    TITLE = "ePlus AI Toolkit"
    SUB_TITLE = "ePlus.DEV"
    ENABLE_COMMAND_PALETTE = False
    BINDINGS = [
        ("d", "toggle_debug", "Debug"),
        ("r", "run_selected", "Run"),
        ("q", "quit_safely", "Quit"),
    ]
    CSS = """
    Screen { background: #0b1924; color: #e7eef6; }
    DashboardHeader, #dashboard_footer { background: #10222f; height: 1; padding: 0 1; }
    #dashboard_info { width: 1fr; height: 1; }
    #dashboard_title { width: 1fr; text-style: bold; text-wrap: nowrap; }
    #local_clock { width: auto; color: #b5c6d4; margin-right: 2; text-wrap: nowrap; }
    #play_subscriptions, #footer_support Link { width: auto; color: #59e2ee; text-style: underline; }
    #dashboard_footer { dock: bottom; }
    #footer_actions { width: 1fr; height: 1; }
    #footer_support { width: auto; height: 1; align-horizontal: right; }
    #support_label { width: auto; }
    #support_label, #announcements_link { margin-right: 1; }
    #dashboard_footer Button {
        width: auto; min-width: 0; height: 1; min-height: 1; margin-right: 1;
        border: none; background: #10222f; color: #d6e5f0;
    }
    #dashboard_footer #exit { margin-right: 0; }
    #dashboard_footer Button:focus, #dashboard_footer Button:hover { color: #59e2ee; }
    #screen { height: 1fr; min-height: 0; padding: 0 1; }
    #screen .group_panel Button, #choose_account { border: round #557287; background: #10222f; }
    #screen .group_panel Button.-primary { border: round #499be9; background: #086ccd; color: #f4fbff; }
    #details { height: 3; margin-bottom: 1; }
    #device, #account {
        width: 1fr; height: 3; background: #12263d;
        border: round #295a7e; padding: 0 1;
    }
    #account { margin-left: 1; }
    #content { height: 1fr; min-height: 0; }
    #results { width: 100%; height: 1fr; min-height: 0; overflow-y: auto; scrollbar-size: 1 1; }
    #group_tabs, .action_row, #progress, #status_header, #live_step, #step_controls, #pro_controls { height: auto; }
    #group_tabs Button { background: #10222f; color: #d6e5f0; border-bottom: solid #294453; }
    #group_tabs Button.active-tab { border-bottom: solid #59e2ee; color: #f4fbff; text-style: bold; }
    #group_tabs Button:focus { text-style: bold; }
    #group_tabs Button, .action_row Button {
        width: 1fr; min-width: 0; height: 3; margin: 0 1 0 0;
    }
    #group_tabs #tab_pro, .action_row Button:last-of-type { margin-right: 0; }
    .group_panel {
        height: auto; border: round #557287; background: #10222f;
        padding: 0 1; margin-bottom: 1;
    }
    #welcome_panel, #pro_group { display: none; }
    .workflow-step { display: none; }
    #progress { margin-bottom: 1; border: round #557287; }
    #progress Static { width: 1fr; height: 1; content-align: center middle; color: #aabfd0; }
    #progress .running { background: #103b43; color: #59e2ee; text-style: bold; }
    #progress .verified { color: #a0e5ca; }
    #stack_pro_step { width: 18; margin-left: 1; }
    #stage_pro, #stage_ultra_direct { height: 1; color: #aabfd0; }
    #stack_pro_label { width: 1fr; height: 3; border: round #557287; padding: 0 1; }
    #history { display: none; }
    #history_toggle { width: auto; min-width: 0; height: 1; min-height: 1; padding: 0; border: none;
                      color: #59e2ee; background: #10222f; text-style: underline; }
    #status_header .section, #active_step { width: 1fr; }
    #status_header .section { margin: 0; text-style: bold; }
    #live_step { display: none; background: #103b43; color: #59e2ee; padding: 0 1; text-style: bold; }
    #elapsed { width: auto; }
    #state, #message, #activity { height: auto; }
    #settings_group #reload {
        width: auto; min-width: 0; height: 1; border: none;
        color: #59e2ee; text-style: underline;
    }
    #update_row { height: auto; }
    #update_status { width: 1fr; height: auto; margin-left: 1; color: #b5c6d4; }
    #review_step2 { display: none; }
    #settings_group #quickstart { width: 25; }
    #settings_environment { width: 17; }
    #settings_group #diagnose { width: 21; }
    #nav_home, #nav_quick, #advanced, #sequence, #run_all { display: none; }
    #choose_account { width: 18; min-width: 18; height: 3; margin: 0 0 0 1; }
    #quickstart.checking:disabled, #run.checking:disabled {
        background: #123b31; color: #e5fff2; text-style: bold;
        text-opacity: 1; opacity: 1;
    }
    #ultra_direct_row { height: auto; }
    #ultra_checkout { width: 18; min-width: 0; height: 3; margin-left: 1; }
    #welcome_panel #ultra_scan_stop {
        display: none; width: 18; min-width: 0; height: 3; margin-left: 1;
        border: round #f29d49; background: #9c4a12; color: #fff8ea; text-style: bold;
    }
    #welcome_panel #ultra_scan_stop:hover, #welcome_panel #ultra_scan_stop:focus {
        border: round #ffd089; background: #b85816; color: #ffffff;
    }
    #ultra_product { width: 1fr; margin: 0; }
    #ultra_product > SelectCurrent { border: round #3d5a73; background: #10222f; padding: 0 1; }
    #ultra_product:focus > SelectCurrent { border: round #59e2ee; }
    #ultra_warning { height: auto; color: #f4c775; }
    #welcome_panel #advanced_toggle {
        display: block; width: auto; min-width: 0; height: 1; min-height: 1;
        border: none; padding: 0; color: #59e2ee; text-style: underline;
    }
    #progress { display: none; }
    #refresh_offers { display: none; width: 100%; height: 3; }
    #workflow_actions { display: none; height: auto; }
    #status_panel { min-height: 8; overflow-y: auto; scrollbar-size: 1 1; }

    #welcome { display: none; color: #91e3ff; text-style: bold; height: 1; }
    #quick_hint { display: none; }
    #read_only { display: none; }
    #workflow_actions { height: auto; }
    #form_row { width: 1fr; height: auto; }
    .field { width: 1fr; min-width: 12; height: auto; }
    #advanced_label { display: none; }
    #advanced_label {
        color: #8edff1; text-style: bold; height: 1; margin: 0 0 1 0;
    }
    #step { width: 100%; margin: 0; }
    #run_row { width: 18; height: auto; margin-left: 1; }
    #run { width: 100%; min-width: 0; height: 3; margin: 0; content-align: center middle; }
    #ultra_stop { display: none; width: 100%; min-width: 0; height: 3; margin: 0; }
    #run_row.stopping { width: 24; }
    Screen.ultra-running #mode_hint { display: none; }
    #mode_hint {
        width: 1fr; height: auto; color: #a5c8df;
        padding: 0;
    }
    #next, #stop { display: none; width: 100%; height: 3; margin-top: 1; }
    #status_panel {
        height: 1fr; min-height: 8; border: round #557287;
        background: #10222f; padding: 0 1;
    }
    #state { color: #f2f9ff; text-style: bold; }
    #message { color: #c5ddee; }
    #step_result { color: #8cdfbb; height: auto; }
    #offers_title { display: none; color: #8edff1; text-style: bold; margin-top: 1; }
    #offer_view {
        display: none; height: 8; min-height: 4; margin-top: 1;
        border: round #285a80; background: #081a2d;
    }
    #elapsed, #activity { color: #95c4dd; }
    #activity { display: none; }
    #debug_log {
        display: none; height: 7;
        border: round #294b67; background: #071528;
    }
    #manual { display: none; width: 100%; height: 3; }
    #hint { display: none; }
    Screen.compact #hint { display: none; }
    Screen.compact #details { height: 1; }
    Screen.compact #device, Screen.compact #account { height: 1; border: none; }
    Screen.compact #choose_account { height: 1; min-height: 1; border: none; padding: 0; }
    Screen.compact #quick_hint, Screen.compact #read_only { display: none; }
    Screen.compact #debug_log { height: 5; }
    Screen.compact #settings_group .workflow-step { display: none; }
    Screen.compact #welcome_panel .workflow-step { display: none; }
    Screen.compact #welcome, Screen.compact #review_step2,
    Screen.compact #mode_hint { display: none; }
    Screen.compact .group_panel { max-height: 9; overflow-y: auto; }
    Screen.compact #settings_group .action_row Button {
        height: 1; min-height: 1; border: none; padding: 0;
    }
    Screen.compact #settings_group #quickstart { height: 3; }
    Screen.tiny #settings_group #quickstart { width: 2fr; }
    Screen.tiny #settings_group .action_row Button { width: 1fr; }
    Screen.compact #status_panel { height: 1fr; min-height: 5; }
    Screen.compact #status_panel .section, Screen.compact #state { margin: 0; }
    Screen.compact #progress { border: none; margin: 0; }
    Screen.compact #workflow_actions { margin-top: 0; padding-top: 0; border-top: none; }
    Screen.compact #advanced_label { margin-bottom: 0; }
    Screen.compact #group_tabs Button { height: 2; min-height: 2; }
    Screen.compact #mode_hint { padding: 0; }
    Screen.compact #quickstart { height: 3; }
    Screen.tiny #ultra_checkout, Screen.tiny #welcome_panel #ultra_scan_stop { width: 17; }
    Screen.narrow #form_row { layout: vertical; }
    Screen.stacked-header DashboardHeader { layout: vertical; height: 2; align: right top; }
    Screen.stacked-header #dashboard_info { width: 100%; }
    Screen.stacked-header #local_clock { margin-right: 0; }
    Screen.stacked-title DashboardHeader { height: 3; }
    Screen.stacked-title #dashboard_info { layout: vertical; height: 2; }
    Screen.stacked-title #dashboard_title { width: 100%; }
    Screen.stacked-footer #dashboard_footer { layout: vertical; height: 2; }
    Screen.stacked-footer #footer_actions, Screen.stacked-footer #footer_support { width: 100%; }
    Screen.narrow #mode_hint { padding: 1 0 0 0; }
    """

    def __init__(self, *, repo: Path, selected_step: int = 1,
                 start_sequence: bool = False, initial_debug: bool = False,
                 show_advanced: bool = False, startup_probe: bool = False,
                 initial_tab: str = "settings") -> None:
        super().__init__()
        self.initial_tab = initial_tab if initial_tab in ("settings", "ultra", "pro") else "settings"
        self.repo = repo.resolve()
        self.build = toolkit_build(self.repo)
        self.title = f"{self.TITLE} · {self.build.version}"
        self.update_status = Static(
            "Checking for updates…" if startup_probe and self.build.commit else "",
            id="update_status", markup=False,
        )
        self.initial_step = validate_step(selected_step)
        self.macos_mode = is_macos_platform()
        self.linux_mode = sys.platform == "linux" and not self.macos_mode
        self.native_mode = self.macos_mode or self.linux_mode
        self.windows_mode = sys.platform == "win32" and not self.native_mode
        self.start_sequence = start_sequence
        self.show_advanced = show_advanced
        self.startup_probe = startup_probe
        self._detected_account_device: str | None = None
        self._detected_account_hint: str | None = None
        self.debug_visible = initial_debug
        self.busy = False
        self._diagnosing = False
        self.sequence = False
        self.current_step: int | None = None
        self._child: subprocess.Popen[str] | None = None
        # Read-only scans (Ultra and Pro) can be stopped; opening checkout cannot.
        self._scan_child: subprocess.Popen[str] | None = None
        self._scan_kind: str | None = None
        self._scan_cancel = False
        self._opening_checkout: str | None = None
        self._last_output: deque[str] = deque(maxlen=350)
        self._run_output: deque[str] = deque(maxlen=35)
        self._stop_after_step = False
        self._cancel_requested = False
        self._exit_after_step = False
        self._last_outcome: Outcome | None = None
        self._verified_sequence_steps: set[int] = set()
        self._verified_account: str | None = None
        self._selected_account: str | None = None
        self._history_account: str | None = None
        self._run_checkout_device: str | None = None
        self._environment_checked = False
        self._offer_ready_account: str | None = None
        self._accounts_loading = False
        self._offer_check_ready = False
        self._checked_device: str | None = None
        self._offer_ready_device: str | None = None
        self._selected_account_device: str | None = None
        self._manual_reply: str | None = None
        self._connection_state: ConnectionStatus | None = None
        self._connection_polling = False
        self._connection_generation = 0
        self._started_at: float | None = None
        self._last_activity_at: float | None = None
        self.advanced_visible = False
        self._last_mode = "single"
        self._offer_report: dict | None = None

    def compose(self) -> ComposeResult:
        yield DashboardHeader(self.title)
        with Vertical(id="screen"):
            with Horizontal(id="details"):
                yield Static("Device  •  Auto-detect", id="device")
                yield Static("Account  •  Not checked", id="account")
                yield Button("Choose account", id="choose_account")
            with Horizontal(id="group_tabs"):
                yield Button("Settings", id="tab_settings", classes="active-tab")
                yield Button("Ultra", id="tab_ultra")
                yield Button("Pro", id="tab_pro")
            with Vertical(id="content"):
                with Vertical(id="results"):
                    yield TechnicalLog(id="debug_log", wrap=True, highlight=False, markup=False)
                    with Vertical(id="settings_group", classes="group_panel"):
                        with Horizontal(classes="action_row"):
                            yield Button("Check Device & Offers", id="quickstart", variant="primary")
                            yield Button("Environment", id="settings_environment")
                            yield Button("Diagnose Android", id="diagnose")
                        with Horizontal(id="update_row"):
                            yield Button("Reload", id="reload")
                            yield self.update_status
                        for stage in STAGES[:2]:
                            yield Static(f"○  {stage.number}. {stage.label}",
                                         id=f"stage_{stage.number}", classes="workflow-step")
                    with Vertical(id="welcome_panel", classes="group_panel"):
                        yield Static("ULTRA", id="welcome")
                        yield Static("Choose a step to manage Ultra on the selected Play account.", id="quick_hint")
                        yield Button("Legacy steps  +", id="advanced_toggle")
                        yield Static("Paid Ultra · Full price may be charged. Refunds are not guaranteed.", id="ultra_warning", markup=False)
                        with Horizontal(id="ultra_direct_row"):
                            yield Select(
                                [(f"Ultra {label} · {sku}", sku) for sku, label in ULTRA_LABELS.items()],
                                value=ULTRA,
                                allow_blank=False,
                                id="ultra_product",
                            )
                            yield Button("Run this step", id="ultra_checkout", variant="primary")
                            yield Button("Stop scan", id="ultra_scan_stop", variant="warning")
                        yield Static("Ultra · Ready", id="stage_ultra_direct")
                        with Horizontal(id="progress"):
                            for stage in STAGES[2:]:
                                yield Static(f"○  {stage.number - 1} · Pending", id=f"stage_{stage.number}")
                        yield Button("Run Ultra Step 1", id="review_step2", variant="primary")
                        with Vertical(id="workflow_actions"):
                            yield Button("Check Device & Offers — Step 1", id="refresh_offers", variant="success")
                            with Horizontal(id="step_controls"):
                                with Horizontal(id="form_row"):
                                    with Vertical(classes="field", id="step_field"):
                                        yield Static("Choose a step", id="advanced_label")
                                        yield Select(
                                            [(f"Step {stage.number - 1} · {STEP_TITLES[stage.number]}", stage.number)
                                             for stage in STAGES[2:]],
                                            value=max(2, self.initial_step), id="step", allow_blank=False)
                                with Horizontal(id="run_row"):
                                    yield Button("Run this step", id="run", variant="primary")
                                    yield Button("Stop after this step", id="ultra_stop", variant="primary")
                            yield Static("Confirm each paid step before checkout.", id="mode_hint")
                            yield Button("Run sequence from step", id="sequence")
                            yield Button("Run all", id="run_all")
                            yield Static("Ultra Steps 1–3 can open checkout and require confirmation.", id="read_only")
                    with Vertical(id="pro_group", classes="group_panel"):
                        with Horizontal(id="pro_controls"):
                            yield Static("Scan and review Pro offers", id="stack_pro_label")
                            yield Button("Run this step", id="stack_pro_step", variant="primary")
                        yield Static("Pro · Ready", id="stage_pro")
                    with Vertical(id="status_panel"):
                        with Horizontal(id="status_header"):
                            yield Static("Live Status", classes="section")
                            yield Button("Activity history", id="history_toggle")
                        with Horizontal(id="live_step"):
                            yield Static("", id="active_step")
                            yield Static("00:00", id="elapsed")
                        yield Button("Stop after current step", id="stop", disabled=True)
                        yield Button("Verified in Google Play → Next", id="next", disabled=True)
                        yield Static("", id="activity")
                        yield Static("Ready", id="state")
                        yield Static("", id="message")
                        yield Static("", id="step_result")
                        yield Static("", id="history", markup=False)
                        yield Static("SUPPORTED OFFERS · FIRST PHASE ONLY", id="offers_title")
                        yield RichLog(id="offer_view", wrap=True, highlight=False, markup=False)
                        yield Button("Completed action on Android", id="manual", disabled=True)
                        yield Static("Review Google Play pricing and renewal terms "
                                     "before each checkout.", id="hint")
        with Horizontal(id="dashboard_footer"):
            with Horizontal(id="footer_actions"):
                yield Button("D Debug", id="debug", tooltip="Show or hide the execution log")
                yield Button("R Run", id="footer_run")
                yield Button("Q Quit", id="exit")
            with Horizontal(id="footer_support"):
                yield Static("Support:", id="support_label")
                yield Link("Announcements", url="https://t.me/eplus_news",
                           tooltip="ePlus announcements on Telegram", id="announcements_link")
                yield Link("Group Chat", url="https://t.me/+Qhyc6jQvh0xlYjI1",
                           tooltip="ePlus community chat on Telegram", id="chat_link")

    def on_resize(self, event) -> None:
        extra_version_width = max(0, len(self.build.version) - 7)
        self.screen.set_class(event.size.height < 27, "compact")
        self.screen.set_class(event.size.width < 90, "narrow")
        self.screen.set_class(event.size.width < 62, "tiny")
        self.screen.set_class(event.size.width < 78 + extra_version_width, "stacked-header")
        self.screen.set_class(event.size.width < 57 + extra_version_width, "stacked-title")
        self.screen.set_class(event.size.width < 67, "stacked-footer")

    @on(Button.Pressed, "#group_tabs Button")
    def group_pressed(self, event: Button.Pressed) -> None:
        self._show_group(event.button.id.removeprefix("tab_"))

    def _show_group(self, group: str) -> None:
        for name, panel in (("settings", "settings_group"), ("ultra", "welcome_panel"), ("pro", "pro_group")):
            self.query_one(f"#{panel}").display = group == name
            self.query_one(f"#tab_{name}", Button).set_class(group == name, "active-tab")
        if group == "ultra" and (self.show_advanced or self.start_sequence) and not self.advanced_visible:
            self.advanced_pressed()
        self._sync_stop_button()
        self.query_one("#results").scroll_home(animate=False)

    @on(Button.Pressed, "#settings_environment")
    def environment_pressed(self) -> None:
        self._confirm_stage(0, False)

    @on(Button.Pressed, "#stack_pro_step")
    def pro_stack_pressed(self) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        self._start_pro_stack_scan()

    @on(Button.Pressed, "#nav_home")
    def home_pressed(self) -> None:
        if not self.busy:
            self._set_message("Select Check Device & Offers to begin.")

    @on(Button.Pressed, "#nav_quick")
    def quick_pressed(self) -> None:
        self.quickstart_pressed()

    @on(Button.Pressed, "#reload")
    def reload_pressed(self) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        try:
            os.execv(sys.executable, [sys.executable, str(self.repo / "tui.py")])
        except OSError:
            self.notify("Could not reload toolkit. Close and reopen it.", severity="error")

    @on(Button.Pressed, "#history_toggle")
    def toggle_activity_history(self) -> None:
        history = self.query_one("#history", Static)
        history.display = not history.display
        self.query_one("#history_toggle", Button).label = "Hide history" if history.display else "Activity history"
        if history.display:
            self.call_after_refresh(history.scroll_visible)

    @on(Button.Pressed, "#choose_account")
    def choose_account_pressed(self) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        self._accounts_loading = True
        self.query_one("#review_step2", Button).disabled = True
        self.query_one("#choose_account", Button).disabled = True
        self._set_status("Reading Android accounts...")
        self._set_message("Looking for accounts on the connected device. "
                          "This does not open checkout or change the active Play Store account.")
        self.discover_account_candidates()

    def _account_runtime_value(self, command: str, serial: str = "", *, timeout: int = 60,
                               close_apps: bool = False, scan_owner: bool = False) -> str:
        lookup = self.repo / "scripts" / "runtime-lookup.py"
        args = [sys.executable, str(lookup), command]
        if serial:
            args.extend(["--serial", serial])
        if close_apps:
            args.append("--close-apps")
        if scan_owner:
            options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
                       if os.name == "nt" else {"start_new_session": True})
            proc = subprocess.Popen(
                args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8", errors="replace", **options,
            )
            self._register_scan_child(proc)
            try:
                stdout, _ = proc.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                self._kill_process_tree(proc)
                proc.communicate()
                raise
            finally:
                if self._scan_child is proc:
                    self._register_scan_child(None)
            returncode = proc.returncode
        else:
            result = subprocess.run(args, capture_output=True, text=True, errors="replace",
                                    timeout=timeout, check=False)
            returncode, stdout = result.returncode, result.stdout
        match = re.fullmatch(r"RUNTIME_RESULT:([A-Za-z0-9+/=]*)", (stdout or "").strip())
        if returncode or not match:
            raise RuntimeError("Android account lookup failed")
        return base64.b64decode(match.group(1), validate=True).decode("utf-8")

    @work(thread=True, exclusive=True, group="account-candidates")
    def discover_account_candidates(self, serial: str = "", generation: int | None = None) -> None:
        accounts = None
        try:
            if not serial:
                if generation is not None:
                    raise RuntimeError("Startup account lookup needs a unique existing transport")
                if self.windows_mode:
                    connection = self._connection_state
                    if connection and connection.state == "connected" and len(connection.devices) == 1:
                        serial = connection.devices[0]
                    else:
                        serial = self._account_runtime_value("device")
                else:
                    serial = self._checked_device or self._account_runtime_value("device")
            if not serial or not re.fullmatch(r"[A-Za-z0-9._:/-]{1,90}", serial):
                raise RuntimeError("No unambiguous Android device was found")
            existing = generation is not None or self.windows_mode
            raw = json.loads(self._account_runtime_value(
                "play-accounts-existing" if existing else "play-accounts", serial))
            if not isinstance(raw, list):
                raise ValueError("Android account list was invalid")
            accounts = sorted({x.lower() for x in raw if isinstance(x, str) and
                               re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", x)})
        except (OSError, UnicodeError, ValueError, RuntimeError, subprocess.TimeoutExpired):
            pass
        if generation is None:
            self.call_from_thread(self._account_candidates_loaded, accounts, serial)
        else:
            self.call_from_thread(self._show_detected_accounts, serial, generation, accounts)

    def _show_detected_accounts(self, serial: str, generation: int, accounts: list[str] | None) -> None:
        if (generation != self._connection_generation or self.busy or self._diagnosing
                or self._accounts_loading or self._selected_account or self._verified_account
                or not self._connection_state or self._connection_state.state != "connected"):
            return
        if not serial:
            self.query_one("#account", Static).update("Account  •  Android device not resolved")
            return
        if serial not in self._connection_state.devices:
            return
        if accounts is None:
            self.query_one("#account", Static).update("Account  •  Lookup unavailable; use Choose account")
        elif accounts:
            self._display_account_candidates(accounts, serial)
        else:
            self.query_one("#account", Static).update("Account  •  No Android account detected")

    def _display_account_candidates(self, accounts: list[str], serial: str) -> None:
        identity = mask_email(accounts[0]) if len(accounts) == 1 else f"{len(accounts)} Android accounts"
        self.query_one("#account", Static).update(f"Account  •  {escape(identity)} · Play unverified")
        self._detected_account_device = serial or None
        self._detected_account_hint = identity if serial else None

    def _display_step_one_account(self, *, checking: bool) -> None:
        # Account hints are display-only. Only a fresh Play Store lookup can
        # fill _verified_account and participate in the checkout gate.
        device = self._detected_account_device
        connection = self._connection_state
        if self._checked_device:
            same_device = device == self._checked_device
        else:
            same_device = bool(connection and connection.state == "connected"
                               and device in connection.devices)
        identity = self._detected_account_hint if same_device else None
        if self._selected_account:
            identity = mask_email(self._selected_account)
        status = "Checking…" if checking else "Play unverified"
        label = f"{escape(identity)} · {status}" if identity else status
        self.query_one("#account", Static).update("Account  •  " + label)

    def _account_candidates_loaded(self, accounts: list[str] | None, serial: str = "") -> None:
        self._accounts_loading = False
        self.query_one("#choose_account", Button).disabled = self.busy or self._diagnosing
        self.query_one("#review_step2", Button).disabled = self.busy or self._diagnosing
        if self.busy or self._diagnosing:
            return
        lookup_failed = accounts is None
        accounts = accounts if accounts is not None else []
        options = account_picker_options(accounts)
        can_remove = sys.platform == "win32"
        if lookup_failed:
            self._set_status("Account list unavailable")
            self._set_message("Could not read Android accounts. Check the connection and retry Choose account.")
        elif not accounts:
            self._set_status("No Android accounts detected")
            self._set_message("Open Google Play and select the intended profile, then retry Choose account.")
        elif not options:
            self._set_status("No distinguishable account hints")
            self._set_message("Select the intended profile in Google Play, then retry Choose account.")
        else:
            self._set_status("Account lookup complete")
            self._set_message("Choose an account or close the picker without changing the selection.")
        if not options and not can_remove:
            return
        if accounts and not (self._selected_account or self._verified_account):
            self._display_account_candidates(accounts, serial)
        self.push_screen(AccountPicker(options, has_hidden_accounts=len(options) != len(accounts),
                                       can_remove=can_remove),
                         lambda choice: self._account_picker_closed(choice, serial))

    def _account_picker_closed(self, choice: str | None, serial: str) -> None:
        if choice == AccountPicker.REMOVE:
            self._manage_android_accounts(serial)
        else:
            self._account_chosen(choice, serial)

    def _account_chosen(self, account: str | None, serial: str = "") -> None:
        if not account or self.busy or self._diagnosing:
            return
        self._selected_account = account
        self._selected_account_device = serial or None
        self._reset_account_verification()
        self._show_history(account)
        self.query_one("#account", Static).update("Account  •  " + escape(mask_email(account)) + " (selected)")
        self._update_run_mode()
        self._set_status("Account selected — not yet verified")
        if self.windows_mode:
            self._set_message("Select the same profile in Google Play, then choose an Ultra step.")
        else:
            self._set_message("In Google Play, switch to the selected account. "
                              "Run Check Device & Offers. Selecting a candidate alone "
                              "never authorizes a checkout.")

    def _reset_account_verification(self) -> None:
        self._offer_report = None
        self.query_one("#offer_view", RichLog).clear()
        self.query_one("#offer_view", RichLog).display = False
        self.query_one("#offers_title", Static).display = False
        self._verified_account = None
        self._offer_ready_account = None
        self._offer_check_ready = False
        self._offer_ready_device = None
        self.sequence = False
        self.query_one("#next", Button).display = False
        self.query_one("#next", Button).disabled = True
        self.query_one("#quickstart", Button).display = True
        self.query_one("#quickstart", Button).label = "Check Device & Offers"

    def _manage_android_accounts(self, serial: str) -> None:
        if sys.platform != "win32" or isinstance(self.screen, ModalScreen):
            return
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        self._invalidate_connection_polls()
        self._diagnosing = True
        self._selected_account = None
        self._selected_account_device = None
        self._detected_account_device = None
        self._detected_account_hint = None
        self._reset_account_verification()
        self._render_history(latest_history(self.repo), "Previous run · choose the intended Play account")
        self.query_one("#account", Static).update("Account  •  Not checked")
        for control in ("#choose_account", "#quickstart", "#diagnose", "#refresh_offers"):
            self.query_one(control, Button).disabled = True
        self._update_run_mode()
        self._set_status("Opening Android account settings…")
        self._set_message("Waiting for Android settings to open on the connected device.")
        self.open_android_account_settings(serial)

    @work(thread=True, exclusive=True, group="account-settings")
    def open_android_account_settings(self, serial: str) -> None:
        try:
            result = self._account_runtime_value("android-account-settings-connected", serial, timeout=35)
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired):
            result = "settings_unavailable"
        self.call_from_thread(self._android_account_settings_done, result)

    def _android_account_settings_done(self, result: str) -> None:
        if result == "opened":
            self._set_status("Android account settings opened")
            self.push_screen(SetupNotice(
                "Continue in MuMu",
                "Switch to the MuMu window. In Android settings, select the account and confirm Remove account. "
                "Synced account data will be removed from this device. Then return here.",
                close_label="Done managing",
            ), lambda _: self._finish_account_settings("Run Check Device & Offers to verify the Play account."))
            return
        title = "Could not open Android account settings"
        guidance = {
            "missing_adb": "Set ADB_PATH to an existing adb executable and reopen the toolkit.",
            "device_offline": "Reconnect the intended Android device and retry.",
            "adb_error": "Could not query ADB devices. Run Diagnose Android connection and retry.",
            "multiple_devices": "Leave only the intended MuMu device connected over ADB and try again.",
        }.get(result, "Open Settings in the MuMu window and select Accounts to remove an account.")
        self._set_status(title)
        self.push_screen(SetupNotice(title, guidance),
                         lambda _: self._finish_account_settings(guidance))

    def _finish_account_settings(self, guidance: str) -> None:
        self._diagnosing = False
        for control in ("#choose_account", "#quickstart", "#diagnose", "#refresh_offers"):
            self.query_one(control, Button).disabled = False
        self._update_run_mode()
        self._set_message(guidance)

    @on(Button.Pressed, "#diagnose")
    def diagnose_pressed(self) -> None:
        if self.busy or self._diagnosing:
            return
        self._invalidate_connection_polls()
        self._offer_report = None
        self.query_one("#offer_view", RichLog).clear()
        self.query_one("#offer_view", RichLog).display = False
        self.query_one("#offers_title", Static).display = False
        self._offer_check_ready = False
        self._offer_ready_device = None
        self.query_one("#quickstart", Button).label = "Check Device & Offers"
        self._diagnosing = True
        self.query_one("#diagnose", Button).disabled = True
        self.query_one("#review_step2", Button).disabled = True
        self.query_one("#quickstart", Button).disabled = True
        self.query_one("#quickstart", Button).display = True
        self.query_one("#next", Button).display = False
        self.query_one("#next", Button).disabled = True
        self.sequence = False
        self.query_one("#run", Button).disabled = True
        self._set_status("Inspecting Android connection...")
        self._set_message(
            "Checking local ADB, Android transport and Google One. No checkout, "
            "installation or emulator reset; adb devices may start the local ADB server."
        )
        self.inspect_android_connection()

    @work(thread=True, exclusive=True, group="android-connection")
    def inspect_android_connection(self) -> None:
        try:
            diagnosis = inspect_connection()
        except Exception:
            diagnosis = ConnectionDiagnosis(
                "error", "Connection check could not complete", (),
                "Check the ADB installation and try again. No checkout was started.",
            )
        self.call_from_thread(self._diagnosis_done, diagnosis)

    def _diagnosis_done(self, diagnosis: ConnectionDiagnosis) -> None:
        self._diagnosing = False
        self.query_one("#diagnose", Button).disabled = False
        self.query_one("#quickstart", Button).disabled = False
        self.query_one("#run", Button).disabled = False
        self.query_one("#sequence", Button).disabled = False
        self._set_status(diagnosis.headline)
        self._set_message(diagnosis.guidance)
        self.query_one("#step_result", Static).update("\n".join(diagnosis.details))
        self.query_one("#offers_title", Static).display = False
        self.query_one("#offer_view", RichLog).display = False
        self._update_run_mode()

    def on_mount(self) -> None:
        self._render_history(latest_history(self.repo),
                             "Previous run · choose the intended Play account" if self.windows_mode
                             else "Previous run · select an account and run Step 1 to verify")
        self.set_interval(1, self._refresh_elapsed)
        self.set_interval(5, self._poll_connection)
        if self.native_mode:
            self.query_one("#device", Static).update("Device  •  Auto-detect")
            self.query_one("#quick_hint", Static).update(
                "Check Android and Google AI offers before any subscription step."
            )
            self.query_one("#read_only", Static).update(
                "Ultra Steps 1–3 can charge money. Confirm account, future price and renewal date."
            )
        if self.linux_mode:
            self._set_message(
                "Offer checks can change Android settings. Use Diagnose Android connection to inspect USB first."
            )
        self.query_one("#debug_log", RichLog).display = self.debug_visible
        if self.start_sequence or self.show_advanced:
            self._show_group("ultra")
        elif self.initial_tab != "settings":
            self._show_group(self.initial_tab)
        self._update_run_mode()
        if self.startup_probe:
            self._poll_connection(startup=True)
            if self.build.commit:
                self._check_update()
            else:
                self.update_status.update("Update status unavailable for this build")

    @work(thread=True, exclusive=True, group="toolkit-update")
    def _check_update(self) -> None:
        result = check_toolkit_update(self.repo, self.build)
        try:
            self.call_from_thread(self._show_update, result)
        except RuntimeError:
            pass  # The dashboard closed while the check was running.

    def _show_update(self, result: UpdateStatus) -> None:
        self.update_status.update(result.message)
        if result.notice:
            self.notify(result.message, title="Toolkit update")

    def _invalidate_connection_polls(self) -> None:
        """A pre-operation poll must never overwrite a newer stage or diagnosis."""
        self._connection_generation += 1
        self._connection_polling = False

    def _poll_connection(self, startup: bool = False) -> None:
        if (self.busy or self._diagnosing or self._connection_polling or
                (isinstance(self.screen, ModalScreen) and not isinstance(self.screen, ConnectionNotice)) or
                (isinstance(self.screen, ConnectionNotice) and self.screen._retry_started is not None)):
            return
        self._connection_polling = True
        self._inspect_connection_periodically(self._connection_generation, startup)

    @work(thread=True, exclusive=True, group="connection-monitor")
    def _inspect_connection_periodically(self, generation: int, startup: bool = False) -> None:
        try:
            result = poll_connection()
        except Exception:
            result = ConnectionStatus("adb_error")
        try:
            self.call_from_thread(self._connection_polled, result, generation, startup)
        except RuntimeError:
            pass  # The app was closed while the ADB command was in flight.

    def _connection_polled(self, result: ConnectionStatus, generation: int | None = None,
                           startup: bool = False) -> None:
        if generation is not None and generation != self._connection_generation:
            return
        self._connection_polling = False
        if (self.busy or self._diagnosing or
                (isinstance(self.screen, ModalScreen) and not isinstance(self.screen, ConnectionNotice))):
            return
        previous = self._connection_state
        self._connection_state = result
        changed = previous != result
        if changed:
            # Invalidate results from the prior connection observation, even
            # when the same serial disconnects and later reconnects.
            self._connection_generation += 1
        if result.state == "connected":
            label = "Android connected (ADB)" if len(result.devices) == 1 else "Multiple ADB devices"
            self.query_one("#device", Static).update("Device  •  " + label)
            if changed and previous and previous.state != "connected":
                self.notify("Android connected. Run Check Device & Offers.")
            if isinstance(self.screen, ConnectionNotice):
                self.screen.dismiss(None)
        else:
            self.query_one("#device", Static).update("Device  •  Not connected")
        # Compare against the device Step 1 actually checked, not the older
        # idle observation. ADB polling alone never enables paid steps.
        checked_device_missing = self._offer_check_ready and (
            not self._offer_ready_device or self._offer_ready_device not in result.devices
        )
        if (result.state != "connected" or checked_device_missing or
                (not self._offer_check_ready and previous and previous.state == "connected" and changed)):
            self._offer_check_ready = False
            self._offer_ready_device = None
            self._offer_report = None
            self.query_one("#offer_view", RichLog).clear()
            self.query_one("#offer_view", RichLog).display = False
            self.query_one("#offers_title", Static).display = False
            self.sequence = False
            self.query_one("#next", Button).display = False
            self.query_one("#next", Button).disabled = True
            self.query_one("#quickstart", Button).display = True
            self.query_one("#quickstart", Button).label = "Check Device & Offers"
            self._update_run_mode()
        if self._detected_account_device and self._detected_account_device not in result.devices:
            self.query_one("#account", Static).update("Account  •  Not checked")
            self._detected_account_device = None
            self._detected_account_hint = None
        if self.startup_probe and changed and not (self._selected_account or self._verified_account):
            if result.state == "connected" and not self._accounts_loading:
                if len(result.devices) == 1:
                    self.discover_account_candidates(result.devices[0], self._connection_generation)
                else:
                    self.query_one("#account", Static).update(
                        "Account  •  Android device not resolved; choose account manually")
        if result.state in ("missing_adb", "disconnected", "adb_error") and changed:
            if isinstance(self.screen, ConnectionNotice):
                return
            if result.state == "missing_adb":
                title = "ADB not found"
                guidance = ("Install Android SDK Platform-Tools and reconnect Android." if self.native_mode
                            else "Run Check Device & Offers to prepare ADB or install Android SDK Platform-Tools.")
            elif result.state == "adb_error":
                title = "ADB is not responding"
                guidance = "Check the ADB installation, then run Check Device & Offers."
            else:
                title = "Android is not connected"
                target = "Connect your Android device" if self.native_mode else "Start MuMu"
                guidance = (f"{target}, enable ADB debugging and approve any Android authorization prompt. "
                            "The connection will be checked again automatically.")
            if startup:
                self._set_message(guidance)
            self.push_screen(ConnectionNotice(title, guidance))

    @on(Button.Pressed, "#advanced_toggle")
    def advanced_pressed(self) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        self.advanced_visible = not self.advanced_visible
        self.query_one("#ultra_direct_row").display = not self.advanced_visible
        self.query_one("#ultra_warning").display = not self.advanced_visible
        self.query_one("#stage_ultra_direct").display = not self.advanced_visible
        panel = self.query_one("#workflow_actions", Vertical)
        panel.display = self.advanced_visible
        self.query_one("#progress").display = self.advanced_visible
        self.query_one("#advanced_toggle", Button).label = (
            "Hide legacy steps  −" if self.advanced_visible
            else "Legacy steps  +"
        )
        target = "#run" if self.advanced_visible else "#advanced_toggle"
        self.call_after_refresh(
            lambda: self._reveal_step_control(target)
        )

    def _reveal_step_control(self, selector: str) -> None:
        self.query_one(selector).scroll_visible(animate=False, immediate=True)
        if selector == "#run":
            # Keep the bottom border inside the viewport on compact terminals.
            self.query_one("#results").scroll_relative(y=1, animate=False, immediate=True)

    @on(Select.Changed, "#step")
    def step_changed(self) -> None:
        self._update_run_mode()

    def _update_run_mode(self) -> None:
        if len(self.query("#ultra_checkout")):
            disabled = self.busy or self._diagnosing or self._accounts_loading
            self.query_one("#ultra_checkout", Button).disabled = disabled
            self.query_one("#ultra_product", Select).disabled = disabled
            self.query_one("#advanced_toggle", Button).disabled = disabled
        if len(self.query("#review_step2")):
            self.query_one("#review_step2", Button).disabled = (
                self.busy or self._diagnosing or self._accounts_loading
            )
        if self.busy or self._diagnosing:
            for control in ("#step", "#run", "#sequence"):
                if len(self.query(control)):
                    self.query_one(control).disabled = True
            return
        # Textual can deliver a queued Select.Changed while its screen is
        # being unmounted (especially on Windows). Ignore stale UI events.
        if not len(self.query("#step")):
            return
        picker = self.query_one("#step", Select)
        picker.disabled = False
        self.query_one("#refresh_offers", Button).display = False
        run = self.query_one("#run", Button)
        run.disabled = False
        run.label = "Start sequence" if self.start_sequence else "Run this step"
        hint = "Each paid run checks the device, Play account and offer before checkout."
        if picker.value == 3:
            hint = "Ultra Step 2 checks the existing 30 GB + Gmail Add-on bundle. " + hint
        self.query_one("#mode_hint", Static).update(hint)

    def action_toggle_advanced(self) -> None:
        self.advanced_pressed()

    def _refresh_elapsed(self) -> None:
        # Textual may fire a queued interval while the screen is unmounting.
        # Avoid selecting widgets after shutdown (especially on Windows).
        if not self.is_mounted or not len(self.query("#elapsed")):
            return
        if not self.busy or self._started_at is None:
            return
        elapsed = int(time.monotonic() - self._started_at)
        self.query_one("#elapsed", Static).update(f"{elapsed // 60:02d}:{elapsed % 60:02d}")
        if self.current_step == 1:
            self.query_one("#quickstart", Button).label = f"Checking offers… {elapsed}s"
        elif self.current_step is not None:
            self.query_one("#quickstart", Button).label = f"Running Ultra Step {self.current_step - 1}… {elapsed}s"
        if self.current_step is not None:
            self.query_one("#run", Button).label = f"Running {self._step_label(self.current_step)}… {elapsed}s"
        if self._last_activity_at is not None:
            idle = int(time.monotonic() - self._last_activity_at)
            if idle >= 30:
                waiting = ""
                if self._stop_after_step and self.current_step not in (0, 1):
                    waiting = "Exit queued. " if self._exit_after_step else "Stop queued. "
                self._set_activity(
                    f"{waiting}No new output for {idle}s. Check "
                    f"{'Android' if self.native_mode else 'MuMu'} or technical details."
                )

    @staticmethod
    def _step_label(step: int) -> str:
        return f"Ultra Step {step - 1}" if step >= 2 else f"Step {step}"

    def _set_workflow(self, step: int, state: str) -> None:
        marker = {"running": "●", "done": "✓", "review": "!"}.get(state, "○")
        if step not in range(len(STAGES)):
            return
        label = f"{step}. {STEP_TITLES[step]}"
        nodes = self.query(f"#stage_{step}")
        if len(nodes):
            node = nodes.first()
            if step >= 2:
                icon, text = {
                    "pending": ("○", "Pending"), "attempted": ("↺", "Attempted"),
                    "running": ("●", "Running"), "verified": ("✓", "Verified"),
                    "review": ("!", "Review"), "done": ("✓", "Done"),
                }[state]
                node.update(f"{icon} {step - 1} · {text}")
                node.set_class(state == "running", "running")
                node.set_class(state == "verified", "verified")
            else:
                node.update(f"{marker}  {label}")

    def _set_message(self, value: str) -> None:
        self.query_one("#message", Static).update(value)

    def _set_activity(self, value: str) -> None:
        activity = self.query_one("#activity", Static)
        activity.update(value)
        activity.display = bool(value)

    def _set_status(self, value: str) -> None:
        status = self.query_one("#state", Static)
        status.update(value)
        status.display = bool(value)

    def _selected(self) -> int:
        step = int(self.query_one("#step", Select).value)
        return validate_step(step)

    def _checkout_device(self) -> str | None:
        if self.windows_mode and self._selected_account_device:
            return self._selected_account_device
        return self._offer_ready_device if self._offer_check_ready else None

    @work(thread=True, exclusive=True, group="checkout-profile")
    def _read_checkout_profile(self, step: int, sequence: bool, previous_verified: bool) -> None:
        try:
            data = json.loads(self._account_runtime_value("active-play-profile"))
        except subprocess.TimeoutExpired:
            data = {"status": "lookup_timeout"}
        except (OSError, RuntimeError, ValueError):
            data = None
        self.call_from_thread(self._checkout_profile_ready, step, sequence, previous_verified, data)

    def _checkout_profile_ready(self, step: int, sequence: bool, previous_verified: bool, data) -> None:
        self._diagnosing = False
        for control in ("#choose_account", "#quickstart", "#diagnose"):
            self.query_one(control, Button).disabled = False
        next_button = self.query_one("#next", Button)
        next_button.disabled = not next_button.display
        self._update_run_mode()
        data = data if isinstance(data, dict) else {}
        status = data.get("status")
        account = data.get("account")
        serial = data.get("serial")
        if (status == "ready"
                and isinstance(account, str) and isinstance(serial, str)
                and re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", account)
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,89}", serial)):
            account = account.lower()
            if self._selected_account_device and serial != self._selected_account_device:
                self._set_status("Android device changed")
                self._set_message("Reconnect the selected device before retrying this step.")
                return
            if self._selected_account and account != self._selected_account:
                self._set_status("Google Play is using a different account")
                self._set_message("Switch to the selected profile in Google Play, then retry this step.")
                return
            self._set_status("Active Play account identified")
            self._set_message("Review the account and terms before starting this step.")
            self._confirm_stage(step, sequence, previous_verified, active_profile=(account, serial))
            return
        title, guidance = self._profile_failure(status)
        self._set_status(title)
        self._set_message(guidance)
        self.push_screen(SetupNotice(title, guidance))

    @staticmethod
    def _profile_failure(status) -> tuple[str, str]:
        return {
            "device_missing": ("Android is not connected", "Start MuMu and connect the intended device over ADB."),
            "device_ambiguous": ("Multiple Android devices are connected", "Leave the intended device connected and retry."),
            "adb_missing": ("ADB is unavailable", "Run Diagnose Android connection and check the ADB installation."),
            "adb_error": ("Could not query ADB", "Run Diagnose Android connection, then retry the selected step."),
            "adb_shell_unresponsive": (
                "Android is not responding over ADB",
                "ADB lists the device, but Android is not responding to shell commands. "
                "Restart the Android instance, wait for the home screen to load, then retry the selected step.",
            ),
            "ui_capture_failed": (
                "Could not read the Android screen",
                "Unlock Android, open Google Play and dismiss any system dialogs. Retry the selected step "
                "once Google Play is visible. If the error persists, restart the Android instance.",
            ),
            "lookup_timeout": (
                "Google Play account lookup timed out",
                "Open Google Play and wait for the home screen to load. Then retry the selected step.",
            ),
        }.get(status if isinstance(status, str) else "", (
            "Could not identify the active Play account",
            "On Android, select the intended account in Google Play, close the profile menu, then retry this step.",
        ))

    def _confirm_stage(self, step: int, sequence: bool,
                       previous_verified: bool = False, *,
                       active_profile: tuple[str, str] | None = None) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        if step not in range(len(STAGES)):
            return
        paid = step >= 2
        account = self._selected_account or self._offer_ready_account
        device = self._checkout_device()
        if paid:
            if active_profile is not None:
                account, device = active_profile
            elif not account or not device:
                self._invalidate_connection_polls()
                self._diagnosing = True
                for control in ("#choose_account", "#quickstart", "#diagnose", "#next"):
                    self.query_one(control, Button).disabled = True
                self._update_run_mode()
                self._set_status("Reading the active Google Play account...")
                self._set_message("Open the intended Play profile on Android.")
                self._read_checkout_profile(step, sequence, previous_verified)
                return
            if previous_verified and (account, device) != (self._history_account, self._run_checkout_device):
                self._set_status("Play account or device changed")
                self._set_message("Return to the account and device used in the previous step before continuing the sequence.")
                return
        # A cached identity must still match the connected device. The read-only
        # offer catalogue itself is not a checkout prerequisite.
        if paid and active_profile is None and device and self._connection_state and (
                self._connection_state.state != "connected"
                or device not in self._connection_state.devices):
            self._offer_check_ready = False
            self._set_status("Android device changed")
            self._set_message("Reconnect the intended device and retry the selected step. No checkout started.")
            return
        if step == 2:
            title = "Review the 30 GB plan and Gmail add-on?"
            message = "Check that Google Play lists both items."
        elif step == 3:
            title = "Replace the Gmail add-on with Ultra?"
            message = ("Check that Google Play keeps the 30 GB plan and replaces the Gmail add-on with Ultra. "
                       "If Google Play shows an unexpected charge due today, cancel and review the change.")
        elif step == 4:
            title = "Remove the 30 GB plan?"
            message = "Check that Google Play removes the 30 GB plan and keeps Ultra."
        else:
            self._start(step, sequence)
            return
        message += (" Confirming in Google Play can charge your payment method. Check the amount "
                    "due today, renewal price and renewal date before confirming.")
        if step >= 2 and account:
            message += f" Expected account: {mask_email(account)}. Check the checkout account."
        if previous_verified:
            message = ("Confirm the previous stage ACTUALLY changed the Google Play "
                       "subscription/renewal date. " + message)
        if step >= 2 and step == self.current_step and self._last_outcome and self._last_outcome.code not in (
                "listed", "environment_ok", "checkout_requested"):
            message = ("RETRY SAFETY: Check Google Play subscriptions, pending transactions "
                       "and payment history first. Do not repeat if a transaction is "
                       "pending or the plan already changed. This retries only the "
                       "selected step, with a fresh environment, account and offer check.\n\n"
                       + message)
        def approved(result: bool) -> None:
            if not result:
                return
            if active_profile is None and (account != (self._selected_account or self._offer_ready_account)
                                           or device != self._checkout_device()):
                self._set_message("The selected account or device changed. Choose the step again.")
                return
            if active_profile is None:
                self._start(step, sequence)
            else:
                self._start(step, sequence, active_profile=active_profile)

        self.push_screen(Approval(title, message), approved)

    def _render_offer_catalog(self) -> None:
        """Separate supported checkout rows from read-only SKU observations."""
        view = self.query_one("#offer_view", RichLog)
        view.clear()
        state = offer_list_state(self._offer_report)
        observed = parse_step1(self._offer_report, include_fixed=True) if state in ("partial", "observed") else []
        if observed:
            view.write("OBSERVED OFFERS (READ-ONLY)")
        elif state == "empty":
            view.write("No matching offers returned in this scan.")
        else:
            view.write("No verified offer results are available.")
        for item in observed:
            for line in offer_details(item).splitlines():
                view.write(line, scroll_end=False)
        view.display = True
        self.query_one("#offers_title", Static).display = True
        view.call_after_refresh(lambda: view.scroll_home(animate=False))

    def _pro_device(self) -> str | None:
        serial = self._checkout_device()
        connection = self._connection_state
        if not serial and connection and connection.state == "connected" and len(connection.devices) == 1:
            serial = connection.devices[0]
        return serial

    def _lock_pro_controls(self, title: str, activity: str, *, ultra: bool = False,
                           scanning: bool = False) -> tuple[int | None, tuple]:
        """Mark a Pro action busy and disable every way to start another step."""
        self.busy = True
        previous_step = self.current_step
        self.current_step = None
        self._opening_checkout = None if scanning else ("Ultra" if ultra else "Pro")
        self._invalidate_connection_polls()
        self._exit_after_step = False
        self._started_at = time.monotonic()
        self._last_activity_at = None
        controls = [self.query_one(selector) for selector in (
            "#stack_pro_step", "#stack_pro_label", "#settings_environment", "#ultra_checkout", "#ultra_product", "#advanced_toggle",
            "#review_step2", "#quickstart", "#choose_account", "#diagnose",
            "#run", "#refresh_offers", "#step", "#next",
        )]
        previous = [control.disabled for control in controls]
        for control in controls:
            control.disabled = True
        self.query_one("#offers_title", Static).display = False
        self.query_one("#offer_view", RichLog).display = False
        self.query_one("#step_result", Static).update("")
        self._set_activity(activity)
        self.query_one("#active_step", Static).update(title)
        self.query_one("#live_step").display = True
        self._set_status("")
        self._sync_stop_button()
        if not ultra:
            self._set_pro_state("Scanning")
        self._set_message("")
        self._refresh_elapsed()
        self.query_one("#status_panel").scroll_home(animate=False)
        return previous_step, tuple(zip(controls, previous))

    # -- Pro offer review ---------------------------------------------------
    # The dashboard only scans and displays metadata; subscriptions use Google One.

    def _set_pro_state(self, state: str) -> None:
        self.query_one("#stage_pro", Static).update(f"Pro · {state}")

    def _start_pro_stack_scan(self, active_profile: tuple[str, str] | None = None) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            if active_profile is not None:
                self._set_pro_state("Ready")
                if not self.busy:
                    self._set_status("Pro · Scan deferred")
                    self._set_message("Another account or device check is running. Retry when it finishes.")
            return
        self._set_pro_state("Scanning")
        if active_profile is not None:
            account, serial = active_profile
        else:
            serial = self._pro_device()
            account = self._selected_account or self._offer_ready_account
            if not serial or not account:
                # Same as the Ultra steps: read the account currently active in
                # Google Play instead of requiring a separate offer check first.
                self._invalidate_connection_polls()
                self._diagnosing = True
                for control in self._PRO_PROFILE_LOCKS:
                    self.query_one(control).disabled = True
                self._set_status("Pro · Reading the active Google Play account...")
                self._set_message("Closing Google One / Google Pay if open. Keep the intended Play profile ready.")
                self._read_pro_stack_profile()
                return
        previous_step, controls = self._lock_pro_controls(
            "Scan Pro trials", "Reading zero-price Pro offers. No checkout is opened…", scanning=True)
        self._begin_scan("Pro")
        self.run_pro_stack(serial, account, None, previous_step, controls)

    _PRO_PROFILE_LOCKS = ("#choose_account", "#quickstart", "#diagnose", "#next",
                          "#stack_pro_step", "#stack_pro_label")

    @work(thread=True, exclusive=True, group="pro-stack-profile")
    def _read_pro_stack_profile(self) -> None:
        try:
            # Google One / Google Pay are closed first if they are open.
            data = json.loads(self._account_runtime_value("active-play-profile", close_apps=True))
        except subprocess.TimeoutExpired:
            data = {"status": "lookup_timeout"}
        except (OSError, RuntimeError, ValueError):
            data = None
        self.call_from_thread(self._pro_stack_profile_ready, data)

    def _pro_stack_profile_ready(self, data) -> None:
        self._diagnosing = False
        for control in self._PRO_PROFILE_LOCKS:
            self.query_one(control).disabled = False
        next_button = self.query_one("#next", Button)
        next_button.disabled = not next_button.display
        self._update_run_mode()
        data = data if isinstance(data, dict) else {}
        status, account, serial = data.get("status"), data.get("account"), data.get("serial")
        if (status == "ready" and isinstance(account, str) and isinstance(serial, str)
                and re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", account)
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,89}", serial)):
            account = account.lower()
            if self._selected_account_device and serial != self._selected_account_device:
                self._set_pro_state("Failed")
                self._set_status("Android device changed")
                self._set_message("Reconnect the selected device before scanning. No checkout started.")
                return
            if self._selected_account and account != self._selected_account:
                self._set_pro_state("Failed")
                self._set_status("Google Play is using a different account")
                self._set_message("Switch to the selected profile in Google Play, then retry. No checkout started.")
                return
            self._start_pro_stack_scan(active_profile=(account, serial))
            return
        title, guidance = self._profile_failure(status if isinstance(status, str) else "")
        self._set_pro_state("Failed")
        self._set_status(title)
        self._set_message(guidance)
        self.push_screen(SetupNotice(title, guidance))

    def _run_pro_stack_process(self, serial: str, account: str, approved: list[str] | None = None) -> tuple[bool, str]:
        command = [sys.executable, str(self.repo.resolve() / "pro_trial_stack.py"),
                   "--serial", serial, "--account", account]
        command += ["--launch", "--approved", ",".join(approved)] if approved else ["--scan"]
        scanning = not approved
        try:
            result = run_child(
                command, timeout=240, cancellable=scanning,
                on_start=self._register_scan_child if scanning else None,
                cwd=self.repo, env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
        except subprocess.TimeoutExpired:
            return False, "TIMEOUT"
        except OSError:
            return False, "START_FAILED"
        output = (result.stdout or "").strip()
        return result.returncode == 0, output

    @work(thread=True, exclusive=True, group="pro-trial-stack")
    def run_pro_stack(self, serial: str, account: str, approved: list[str] | None,
                      previous_step: int | None, controls: tuple) -> None:
        ok, output = self._run_pro_stack_process(serial, account, approved)
        handler = self.pro_stack_launched if approved else self.pro_stack_scanned
        self.app.call_from_thread(handler, ok, output, serial, account, previous_step, controls)

    def _pro_stack_failure(self, output: str, *, launching: bool = False) -> str:
        if output == "TIMEOUT":
            return ("Pro trial stacking timed out. "
                    + ("The checkout result is UNKNOWN: check Android and Google Play before retrying."
                       if launching else "Check Google One and retry. No checkout was started."))
        if output == "START_FAILED":
            return "Could not start Pro trial stacking. Check the toolkit environment. No checkout started."
        lines = output.splitlines()
        if PRO_STACK_CHANGED_MARKER in lines:
            return ("The observed offers changed since you reviewed them. No checkout was opened. "
                    "Scan again and review the new list.")
        issue = cli_issue_outcome(lines, 1)
        if issue:
            return f"{issue.title}. {issue.instruction}"
        detail = next((line for line in reversed(lines) if line.startswith("[X] ")), "")
        text = detail[4:] if detail else "Check Google One, ADB and Frida."
        return (f"Pro trial stacking stopped: {text} "
                + ("Check Google Play before retrying." if launching else "No checkout started."))

    def _end_pro_action(self, previous_step: int | None, controls: tuple) -> bool:
        """Release the Pro lock. Returns False when the toolkit is exiting."""
        self._refresh_elapsed()
        self.current_step = previous_step
        self._opening_checkout = None
        self.busy = False
        self._sync_stop_button()
        if self._exit_after_step:
            self.exit()
            return False
        for control, disabled in controls:
            control.disabled = disabled
        self._set_activity("")
        self.query_one("#live_step").display = False
        return True

    def pro_stack_scanned(self, ok: bool, output: str, serial: str, account: str,
                          previous_step: int | None, controls: tuple) -> None:
        trials = parse_pro_stack_scan(output) if ok else None
        stopped = self._finish_scan()
        if not self._end_pro_action(previous_step, controls):
            return
        if stopped:
            self._scan_stopped("Pro")
            return
        if trials is None:
            self._set_pro_state("Failed")
            self._set_status("Pro · Scan failed")
            self._set_message(escape(self._pro_stack_failure(output)))
            return
        if not trials:
            self._set_pro_state("Completed")
            self._set_status("Pro · No offers observed")
            self._set_message("No zero-price first phases were observed. Eligibility remains unknown.")
            return
        self._set_pro_state("Review")
        summary = f"Pro · {len(trials)} offer(s) observed"
        partial = pro_scan_is_partial(output)
        if partial:
            summary += " · Some products could not be fetched"
        self._set_status(summary)
        self._set_message("Review the offers. Continue requests an Android checkout; the result is not guaranteed.")

        def finished(products: list[str] | None) -> None:
            self._pro_review_finished(products, serial, account)

        self.push_screen(ProOfferReview(trials, partial=partial), finished)

    def _pro_review_finished(self, products: list[str] | None, serial: str, account: str) -> None:
        if not products or self._exit_after_step:
            if not self.busy:
                self._set_pro_state("Ready")
                self._set_status("Pro · Review cancelled")
                self._set_message("No checkout opened. Confirm eligibility in Google One.")
            return
        previous_step, controls = self._lock_pro_controls(
            "Launch Pro checkout", "Opening Google Play checkout (cannot stop mid-launch; Q Quit waits).")
        self.run_pro_stack(serial, account, products, previous_step, controls)

    def pro_stack_launched(self, ok: bool, output: str, serial: str, account: str,
                           previous_step: int | None, controls: tuple) -> None:
        launched = ok and PRO_STACK_LAUNCHED_MARKER in output.splitlines()
        if not self._end_pro_action(previous_step, controls):
            return
        if launched:
            self._set_pro_state("Completed")
            self._set_status("Pro · Checkout opened on Android")
            self._set_message("A Google Play checkout is open on Android. Nothing is confirmed yet. "
                              "Review the items, amount due today and renewal dates, then tap Subscribe "
                              "yourself. Verify the result in Google Play subscriptions.")
        else:
            self._set_pro_state("Failed")
            refused = output == "START_FAILED" or PRO_STACK_CHANGED_MARKER in output.splitlines()
            self._set_status("Pro · Checkout was not opened" if refused else "Pro · Checkout outcome unknown")
            self._set_message(escape(self._pro_stack_failure(output, launching=True)))

    def _set_ultra_state(self, state: str) -> None:
        self.query_one("#stage_ultra_direct", Static).update(f"Ultra · {state}")

    @on(Select.Changed, "#ultra_product")
    def ultra_product_changed(self) -> None:
        if not self.busy and not self._diagnosing:
            self._set_ultra_state("Ready")

    @on(Button.Pressed, "#ultra_checkout")
    def ultra_checkout_pressed(self) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        product = self.query_one("#ultra_product", Select).value
        if product not in ULTRA_LABELS:
            return
        self._set_ultra_state("Scanning")
        previous, controls = self._lock_pro_controls(
            "Prepare Ultra checkout", "Checking active Play account and price. No checkout opened.",
            ultra=True, scanning=True,
        )
        self._begin_scan("Ultra")
        self.run_ultra_checkout(None, None, None, previous, controls, product)

    # -- Stoppable read-only scans (Ultra and Pro) ---------------------------
    # Only scans that cannot open checkout get a Stop button. Opening checkout
    # is never interrupted because its remote outcome would be unknown.

    @staticmethod
    def _kill_process_tree(child) -> None:
        """Terminate a read-only child and its descendants (never a checkout)."""
        kill_process_tree(child)

    def _begin_scan(self, kind: str) -> None:
        self._scan_kind, self._scan_cancel = kind, False
        stop = self.query_one("#stop", Button)
        stop.label, stop.disabled = "Stop scan", False
        self._sync_stop_button()

    def _finish_scan(self) -> bool:
        """Clear the scan state; True when the user stopped the scan."""
        stopped = self._scan_kind is not None and self._scan_cancel
        self._scan_kind, self._scan_cancel = None, False
        return stopped

    def _register_scan_child(self, child) -> None:
        """Called from the worker thread when the scan process starts or ends."""
        self._scan_child = child
        if child is not None and self._scan_cancel:
            self._kill_process_tree(child)

    def _cancel_scan(self) -> None:
        if not self.busy or self._scan_kind is None or self._scan_cancel:
            return
        self._scan_cancel = True
        stop = self.query_one("#stop", Button)
        stop.label, stop.disabled = "Stopping scan...", True
        self._sync_stop_button()
        self._set_status(f"Stopping {self._scan_kind} scan...")
        self._set_message("Stopping the read-only scan. No checkout was opened.")
        self.terminate_scan(self._scan_child)

    @work(thread=True, exclusive=True, group="scan-cancel")
    def terminate_scan(self, child) -> None:
        if child is None:
            return  # Not started yet; the worker stops it as soon as it starts.
        try:
            self._kill_process_tree(child)
        except (OSError, subprocess.TimeoutExpired) as error:
            self.call_from_thread(self._set_message, f"Cannot stop the scan: {error}. Open Debug.")

    def _scan_stopped(self, kind: str) -> None:
        (self._set_ultra_state if kind == "Ultra" else self._set_pro_state)("Ready")
        self._set_status(f"{kind} · Scan stopped")
        self._set_message("Scan stopped. No checkout was opened.")

    def _record_ultra_output(self, stdout: str, stderr: str, serial: str | None) -> None:
        """Record sanitized Ultra runner lines in the technical Debug log."""
        for raw in (stdout or "").splitlines() + (stderr or "").splitlines():
            line = raw.strip()
            if not line:
                continue
            if line.startswith("EPLUS_ULTRA_SCAN:"):
                visible = "Ultra bundle scan completed."
            elif line == LAUNCHED:
                visible = "Ultra checkout launch requested on Android."
            elif line == CHANGED:
                visible = "Ultra bundle offers changed since review."
            else:
                visible = redact_diagnostic(readable_issue_line(line), serial, source=raw)
            self._record_internal_diagnostic(visible)

    @staticmethod
    def _ultra_failure(output: str, *, launching: bool = False) -> tuple[str, str, tuple[str, str] | None]:
        """Map Ultra runner failures to safe status, message and optional SetupNotice."""
        if output == "TIMEOUT":
            if launching:
                return ("Ultra · Checkout outcome unknown",
                        "Timed out; check Google Play before retrying.", None)
            return ("Ultra · Scan timed out", "Scan timed out. No checkout opened.", None)
        if output == "START_FAILED":
            msg = ("Could not start Ultra checkout. Check the toolkit environment."
                   + (" Check Google Play before retrying." if launching else " No checkout opened."))
            return ("Ultra · Could not start", msg, None)
        lines = output.splitlines()
        issue = cli_issue_outcome(lines, 2 if launching else 1)
        if issue:
            if launching:
                return ("Ultra · Checkout not confirmed", f"{issue.title}. {issue.instruction}", None)
            message = issue.instruction if "No checkout" in issue.instruction else f"{issue.instruction} No checkout opened."
            return (f"Ultra · {issue.title}", message, (issue.title, issue.instruction))
        detail = next((line[4:].strip() for line in reversed(lines) if line.startswith("[X] ")), "")
        if detail:
            safe_detail = escape(redact_diagnostic(detail, source=detail))
            if launching:
                return ("Ultra · Checkout not confirmed",
                        f"{safe_detail} Check Google Play before retrying; checkout outcome is unknown.", None)
            return ("Ultra · Could not verify offers",
                    f"{safe_detail} No checkout opened. Open Debug for details.", None)
        if launching:
            return ("Ultra · Checkout not confirmed",
                    "Check Google Play before retrying; checkout outcome is unknown.", None)
        return ("Ultra · No verified offer",
                "No checkout opened. Check account, device and availability in Google One.", None)

    @work(thread=True, exclusive=True, group="ultra-bundle-checkout")
    def run_ultra_checkout(self, serial, account, approved, previous, controls, product) -> None:
        ok, output, profile_issue = False, "", None
        scanning = approved is None
        try:
            if scanning:
                try:
                    raw_profile = self._account_runtime_value(
                        "active-play-profile", self._selected_account_device or "",
                        close_apps=True, scan_owner=True)
                except subprocess.TimeoutExpired:
                    if not self._scan_cancel:
                        profile_issue = "lookup_timeout"
                        self.call_from_thread(self._record_internal_diagnostic,
                                              "Active Google Play account lookup timed out.")
                    raise RuntimeError("profile lookup timeout")
                except (OSError, RuntimeError, ValueError):
                    if not self._scan_cancel:
                        profile_issue = "runtime_lookup_failed"
                        self.call_from_thread(self._record_internal_diagnostic,
                                              "Active Google Play account lookup failed.")
                    raise RuntimeError("profile lookup failed")
                if self._scan_cancel:
                    raise RuntimeError("scan stopped")
                try:
                    profile = json.loads(raw_profile)
                except ValueError:
                    profile = {}
                if not isinstance(profile, dict):
                    profile = {}
                status = profile.get("status")
                if status != "ready":
                    profile_issue = status if isinstance(status, str) and status else "account_unverified"
                    self.call_from_thread(self._record_internal_diagnostic,
                                          f"Active Play profile check returned: {profile_issue}")
                    raise ValueError("profile not ready")
                serial, account = profile.get("serial"), profile.get("account")
                if (not isinstance(serial, str) or not isinstance(account, str)
                        or not re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", account)
                        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,89}", serial)):
                    profile_issue = "account_unverified"
                    raise ValueError("invalid profile")
                account = account.lower()
                if self._selected_account_device and serial != self._selected_account_device:
                    profile_issue = "device_mismatch"
                    raise ValueError("device mismatch")
                if self._selected_account and account != self._selected_account.lower():
                    profile_issue = "account_mismatch"
                    raise ValueError("account mismatch")
            self._last_activity_at = time.monotonic()
            command = [sys.executable, str(self.repo / "ultra_checkout.py"), "--serial", serial, "--account", account, "--product", product]
            command += ["--approve", approved] if approved else ["--scan"]
            try:
                result = run_child(command, timeout=240, cancellable=scanning,
                                   on_start=self._register_scan_child if scanning else None,
                                   cwd=self.repo, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            except OSError as error:
                output = "START_FAILED"
                self.call_from_thread(self._record_internal_diagnostic, safe_launch_diagnostic(error))
            else:
                stdout = result.stdout or ""
                stderr = result.stderr or ""
                if stdout or stderr:
                    self.call_from_thread(self._record_ultra_output, stdout, stderr, serial)
                ok, output = result.returncode == 0, stdout
                if not ok and not output.strip() and stderr.strip():
                    output = "\n".join(
                        line for line in stderr.splitlines()
                        if line.strip().startswith(("EPLUS_ISSUE:", "[X] "))
                    )
        except subprocess.TimeoutExpired:
            output = "TIMEOUT"
            self.call_from_thread(self._record_internal_diagnostic, "Ultra checkout process timed out.")
        except (OSError, RuntimeError, ValueError, TypeError, AttributeError):
            pass
        self.call_from_thread(self.ultra_checkout_finished, ok, output, serial, account, approved, previous, controls, product,
                              profile_issue=profile_issue)

    def ultra_checkout_finished(self, ok, output, serial, account, approved, previous, controls, product,
                                *, profile_issue: str | None = None) -> None:
        stopped = self._finish_scan() if approved is None else False
        if not self._end_pro_action(previous, controls):
            return
        if stopped:
            self._scan_stopped("Ultra")
            return
        if approved:
            if ok and LAUNCHED in output.splitlines():
                self._set_ultra_state("Completed")
                self._set_status("Ultra · Checkout opened")
                self._set_message(escape(AFTER_LAUNCH))
            elif CHANGED in output.splitlines():
                self._set_ultra_state("Failed")
                self._set_status("Ultra · Offers changed")
                self._set_message("No checkout opened. Run this step again and review the new bundle and price.")
            else:
                self._set_ultra_state("Failed")
                status, message, _ = self._ultra_failure(output, launching=True)
                self._set_status(status)
                self._set_message(message)
            return
        if profile_issue is not None:
            self._set_ultra_state("Failed")
            if profile_issue == "device_mismatch":
                title = "Android device changed"
                guidance = "Reconnect the selected device before retrying this step. No checkout started."
            elif profile_issue == "account_mismatch":
                title = "Google Play is using a different account"
                guidance = "Switch to the selected profile in Google Play, then retry this step. No checkout started."
            elif profile_issue == "runtime_lookup_failed":
                title = "Android device inspection failed"
                guidance = "Check ADB, the selected emulator and the local Debug log. No checkout started."
            else:
                title, guidance = self._profile_failure(profile_issue)
            self._set_status(title)
            self._set_message(guidance)
            self.push_screen(SetupNotice(title, guidance))
            return
        rows = parse_scan(output) if ok else None
        if not rows or rows[-1]["product"] != product:
            self._set_ultra_state("Failed")
            status, message, notice = self._ultra_failure(output, launching=False)
            self._set_status(status)
            self._set_message(message)
            if notice is not None:
                self.push_screen(SetupNotice(*notice))
            return
        self._set_ultra_state("Review")
        self._set_status("Ultra · Review prices")
        def confirmed(accepted: bool) -> None:
            if not accepted or self.busy or self._exit_after_step:
                self._set_ultra_state("Ready")
                self._set_status("Ultra · Review cancelled")
                self._set_message("Review cancelled. No checkout opened.")
                return
            step, locks = self._lock_pro_controls(
                "Open Ultra checkout", "Opening Android checkout (cannot stop mid-launch; Q Quit waits).", ultra=True)
            self.run_ultra_checkout(serial, account, approval_digest(rows), step, locks, product)
        self.push_screen(Approval("Review Ultra checkout (paid)", escape(review_text(rows, mask_email(account)))), confirmed)

    @on(Button.Pressed, "#quickstart")
    def quickstart_pressed(self) -> None:
        self._confirm_stage(1, False)

    @on(Button.Pressed, "#review_step2")
    def review_step_two_pressed(self) -> None:
        if self.windows_mode:
            self._confirm_stage(2, False)

    @on(Button.Pressed, "#refresh_offers")
    def refresh_offers_pressed(self) -> None:
        self._confirm_stage(1, False)

    @on(Button.Pressed, "#run")
    def selected_pressed(self) -> None:
        if self.busy or self._diagnosing or self._accounts_loading:
            return
        if self.query_one("#pro_group").display:
            self._start_pro_stack_scan()
        else:
            self._confirm_stage(self._selected(), self.start_sequence)

    @on(Button.Pressed, "#sequence")
    def sequence_pressed(self) -> None:
        step = self._selected()
        if step < 2:
            self._set_message("Choose an Ultra step to start the subscription sequence.")
            return
        self._confirm_stage(step, True)

    @on(Button.Pressed, "#next")
    def next_pressed(self) -> None:
        if self.busy or self._diagnosing or not self.sequence or self.current_step is None:
            return
        if self._last_outcome is None or not self._last_outcome.can_review:
            return
        next_step = self.current_step + 1
        # Unknown observed offers can never be launched automatically.
        if next_step > 4:
            return
        self._save_history(self._history_account, self.current_step, "user_verified")
        self._verified_sequence_steps.add(self.current_step)
        self._set_workflow(self.current_step, "verified")
        self._confirm_stage(next_step, True, previous_verified=True)

    def _show_history(self, account: str, *, preserve_sequence: bool = False) -> None:
        if not preserve_sequence:
            self._verified_sequence_steps.clear()
        self._render_history(read_history(self.repo, account),
                             f"Recent history · {mask_email(account)}")

    def _render_history(self, entries: list, title: str) -> None:
        labels = {
            "started": "Started; outcome unverified",
            "checkout_requested": "Checkout submitted; verify in Google Play",
            "user_verified": "User verified in Google Play",
            "listed": "Offers loaded",
            "account_unverified": "Account could not be verified",
            "wrong_account": "Account mismatch",
        }
        lines = [title, "↺ = previously attempted; verify current device and account."]
        if not self.busy:
            for stage in STAGES:
                self._set_workflow(stage.number, "pending")
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                step = entry.get("step")
                if type(step) is int and 0 <= step < len(STAGES):
                    if step >= 2:
                        self._set_workflow(step, "verified" if step in self._verified_sequence_steps else "attempted")
                    else:
                        self.query_one(f"#stage_{step}", Static).update(f"↺  {step}. {STEP_TITLES[step]}")
        completed_steps = set()
        for entry in reversed(entries):
            if isinstance(entry, dict) and isinstance(entry.get("step"), int):
                step = entry["step"]
                if entry.get("status") == "started":
                    if step in completed_steps:
                        completed_steps.discard(step)
                        continue
                else:
                    completed_steps.add(step)
                fallback = "Stopped" if step <= 1 else "Stopped; review Google Play before retrying"
                status = labels.get(entry.get("status"), fallback)
                lines.append(f"Step {step} · {status} · {entry.get('at', '')}")
                if len(lines) >= 8:
                    break
        if not entries:
            lines.append("No saved runs.")
        self.query_one("#history", Static).update("\n".join(lines))

    def _save_history(self, account: str | None, step: int, status: str) -> None:
        try:
            record_history(self.repo, account or "", step, status)
            if account:
                self._show_history(account, preserve_sequence=account == self._history_account)
            else:
                self._render_history(read_history(self.repo, ""),
                                     "Recent history · account not verified")
        except OSError:
            self.notify("Could not save local step history.", severity="warning")

    @on(Button.Pressed, "#stop")
    @on(Button.Pressed, "#ultra_stop")
    @on(Button.Pressed, "#ultra_scan_stop")
    def stop_pressed(self) -> None:
        if not self.busy:
            return
        if self._scan_kind is not None:
            self._cancel_scan()
        elif self.current_step in (0, 1):
            self._cancel_readonly()
        else:
            self._queue_checkout_stop()

    def _sync_stop_button(self) -> None:
        stop = self.query_one("#stop", Button)
        ultra = self.query_one("#ultra_stop", Button)
        ultra_scan = self.query_one("#ultra_scan_stop", Button)
        ultra_checkout = self.query_one("#ultra_checkout", Button)
        pro_step = self.query_one("#stack_pro_step", Button)
        active = self.busy and self.current_step is not None and self.current_step >= 2
        ultra_scan_active = self.busy and self._scan_kind == "Ultra"
        opening = self.busy and self.current_step is None and self._scan_kind is None
        opening_ultra = opening and self._opening_checkout == "Ultra"
        opening_pro = opening and self._opening_checkout == "Pro"
        ultra.display = active
        ultra.disabled = stop.disabled
        ultra.label = stop.label
        ultra_scan.display = ultra_scan_active
        ultra_scan.disabled = stop.disabled
        ultra_scan.label = "Stopping..." if self._scan_cancel else "Stop scan"
        self.query_one("#footer_run", Button).display = not self.busy
        self.query_one("#run", Button).display = not active
        ultra_checkout.display = not ultra_scan_active
        ultra_checkout.label = "Opening..." if opening_ultra else "Run this step"
        pro_step.label = "Opening..." if opening_pro else "Run this step"
        self.query_one("#run_row").set_class(active, "stopping")
        self.screen.set_class(active, "ultra-running")
        welcome_open = self.query_one("#welcome_panel").display
        ultra_visible = active and welcome_open and self.advanced_visible
        ultra_scan_visible = ultra_scan_active and welcome_open and not self.advanced_visible
        stop.display = self.busy and (
            (self.current_step is not None and not ultra_visible)
            or (self._scan_kind is not None and not ultra_scan_visible)
        )
        if self.is_mounted:
            focused = self.focused
            if ultra_scan_visible and focused is ultra_checkout:
                ultra_scan.focus()
            elif not ultra_scan_active and focused is ultra_scan and welcome_open and not self.advanced_visible and not ultra_checkout.disabled:
                ultra_checkout.focus()

    def _queue_checkout_stop(self) -> None:
        self._stop_after_step = True
        action = "Exit" if self._exit_after_step else "Stop"
        button = self.query_one("#stop", Button)
        button.label = f"{action} queued · waiting for checkout"
        button.disabled = True
        self._sync_stop_button()
        self._set_activity(f"{action} queued. Review the current checkout in Google Play.")
        self._set_message("Finish or review the current checkout on Android. No later step will run.")
        if self._manual_reply == "y\n":
            self._reply_to_child("n\n")

    def _cancel_readonly(self) -> None:
        if not self.busy or self.current_step not in (0, 1) or self._cancel_requested:
            return
        self._cancel_requested = True
        self._stop_after_step = True
        self._set_status("Stopping read-only check...")
        self._set_message("Stopping the local check; no checkout was started.")
        self.query_one("#stop", Button).disabled = True
        self.terminate_readonly_child()

    @work(thread=True, exclusive=True, group="read-only-cancel")
    def terminate_readonly_child(self) -> None:
        child = self._child
        if child is None or child.poll() is not None:
            return
        try:
            if os.name == "nt":
                result = subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"],
                                        capture_output=True, text=True, timeout=8, check=False)
                if result.returncode != 0 and child.poll() is None:
                    raise OSError("taskkill failed")
            else:
                os.killpg(child.pid, signal.SIGTERM)
        except (OSError, subprocess.TimeoutExpired) as error:
            self.call_from_thread(self._set_message,
                                  f"Cannot stop the check: {error}. Open Debug.")

    @on(Button.Pressed, "#exit")
    def exit_pressed(self) -> None:
        self.action_quit_safely()

    @on(Button.Pressed, "#manual")
    def manual_pressed(self) -> None:
        if self.busy and self._manual_reply is not None:
            self._reply_to_child(self._manual_reply)

    def _reply_to_child(self, reply: str) -> None:
        child = self._child
        if child and child.stdin:
            try:
                child.stdin.write(reply)
                child.stdin.flush()
                self._manual_reply = None
                self.query_one("#manual", Button).disabled = True
                self.query_one("#manual", Button).display = False
            except (OSError, ValueError):
                self._set_message("Could not continue the Android prompt. See Debug.")

    @on(Button.Pressed, "#debug")
    def debug_pressed(self) -> None:
        self.action_toggle_debug()

    def action_toggle_debug(self) -> None:
        self.debug_visible = not self.debug_visible
        log = self.query_one("#debug_log", RichLog)
        log.display = self.debug_visible
        if self.debug_visible:
            # Rebuild from the bounded current-run buffer: lines received while
            # details were hidden must not disappear or be duplicated.
            log.clear()
            last_index = len(self._last_output) - 1
            for index, line in enumerate(self._last_output):
                log.write(line, scroll_end=index == last_index)
            self.query_one("#results").scroll_home(animate=False)
            # Follow on the log's own refresh, not the parent screen's:
            # its first visible resize can render previously deferred lines.
            log.refresh(layout=True)
            log.call_after_refresh(
                lambda: log.scroll_end(animate=False, immediate=True, x_axis=False)
                if self.debug_visible else None
            )

    @on(Button.Pressed, "#footer_run")
    def action_run_selected(self) -> None:
        if self.query_one("#settings_group").display:
            self.quickstart_pressed()
        elif self.query_one("#welcome_panel").display and not self.advanced_visible:
            self.ultra_checkout_pressed()
        else:
            self.selected_pressed()

    def action_quit_safely(self) -> None:
        if not self.busy:
            self.exit()
            return
        self._exit_after_step = True
        if self._scan_kind is not None:
            self._cancel_scan()
            self._set_message("Stopping the scan; toolkit will exit when it stops.")
            return
        if self.current_step is None:
            self._set_message("Waiting for the current offer check to finish before exiting.")
            return
        if self.current_step in (0, 1):
            self._cancel_readonly()
            self._set_message("Stopping read-only check; toolkit will exit when it stops.")
        else:
            self._queue_checkout_stop()
            self.query_one("#exit", Button).disabled = True

    def _start(self, step: int, sequence: bool, *, active_profile: tuple[str, str] | None = None) -> None:
        if step not in range(len(STAGES)) or self.busy or self._diagnosing:
            return
        paid = step >= 2
        account = self._selected_account or self._offer_ready_account
        target_device = self._checkout_device()
        if paid and active_profile is not None:
            account, target_device = active_profile
        if paid and (not account or not target_device):
            self._set_status("Choose the Play account")
            self._set_message("Use Choose account to select the intended account on the connected device.")
            return
        if paid and active_profile is None and not self.windows_mode and (
                not self._connection_state
                or self._connection_state.state != "connected"
                or target_device not in self._connection_state.devices):
            self._offer_check_ready = False
            self._set_status("Android device changed")
            self._set_message("Reconnect the intended device and retry the selected step. No checkout started.")
            return
        self._invalidate_connection_polls()
        if (not sequence or self.current_step != step - 1
                or self.current_step not in self._verified_sequence_steps
                or (account, target_device) != (self._history_account, self._run_checkout_device)):
            self._verified_sequence_steps.clear()
        self._history_account = account
        self._run_checkout_device = target_device if step >= 2 else None
        self._save_history(self._history_account, step, "started")
        self._checked_device = None
        if step <= 1:
            self._offer_report = None
            self._environment_checked = False
            self._set_workflow(0, "pending")
            self._offer_check_ready = False
            self._offer_ready_device = None
            self._offer_ready_account = None
        self.query_one("#quickstart", Button).label = "Check Device & Offers"
        self.busy = True
        for selector in ("#stack_pro_step", "#stack_pro_label", "#settings_environment"):
            self.query_one(selector).disabled = True
        self.query_one("#review_step2", Button).disabled = True
        self.query_one("#reload", Button).disabled = True
        self.query_one("#refresh_offers", Button).disabled = True
        self._update_run_mode()
        self.sequence = sequence
        self.current_step = step
        if step >= 2:
            self.query_one("#step", Select).value = step
        self._stop_after_step = False
        self._cancel_requested = False
        self._exit_after_step = False
        self._last_outcome = None
        self._manual_reply = None
        self._verified_account = None
        self._last_output.clear()
        self._run_output.clear()
        self.query_one("#debug_log", RichLog).clear()
        self.query_one("#offer_view", RichLog).clear()
        self.query_one("#offer_view", RichLog).display = False
        self.query_one("#offers_title", Static).display = False
        self.query_one("#device", Static).tooltip = None
        self.query_one("#device", Static).update("Device  •  Auto-detect")
        if step == 1:
            self._display_step_one_account(checking=True)
        else:
            self.query_one("#account", Static).update("Account  •  Not checked")
        self.query_one("#manual", Button).display = False
        self.query_one("#manual", Button).disabled = True
        self._started_at = time.monotonic()
        self._last_activity_at = self._started_at
        self.query_one("#elapsed", Static).update("00:00")
        step_label = self._step_label(step)
        self.query_one("#active_step", Static).update(f"{step_label} · {STEP_TITLES[step]}")
        self.query_one("#live_step").display = True
        self.query_one("#status_panel").scroll_home(animate=False)
        self._set_activity(
            "Connecting to Android diagnostics..." if self.native_mode
            else "Connecting to MuMu and preparing tools..."
        )
        quick_check = self.query_one("#quickstart", Button)
        quick_check.disabled = True
        quick_check.add_class("checking")
        run_button = self.query_one("#run", Button)
        run_button.add_class("checking")
        run_button.label = f"Running {step_label}… 0s"
        if step == 1:
            quick_check.label = "Checking offers… 0s"
        else:
            quick_check.label = f"Running {step_label}… 0s"
        self.query_one("#diagnose", Button).disabled = True
        self.query_one("#quickstart", Button).display = True
        self.query_one("#choose_account", Button).disabled = True
        self.query_one("#run", Button).disabled = True
        self.query_one("#sequence", Button).disabled = True
        self.query_one("#step", Select).disabled = True
        self.query_one("#next", Button).disabled = True
        self.query_one("#stop", Button).disabled = False
        self.query_one("#stop", Button).label = "Stop check" if step <= 1 else "Stop after this step"
        self.query_one("#stop", Button).display = True
        self._sync_stop_button()
        self.query_one("#next", Button).display = False
        self.query_one("#step_result", Static).update("")
        self._set_workflow(step, "running")
        self._set_status("")
        self._set_message(
            "Checking Android over ADB. Setup may alter Frida or device settings." if self.linux_mode
            else ""
        )
        self.run_stage(step)

    def _execute(self, command: list[str]) -> int:
        """Run the existing engine and send output to the TUI without blocking it."""
        # Windows Python defaults to a locale code page when stdout is piped.
        # Force UTF-8 for nested setup/CLI Python processes without changing billing logic.
        child_env = os.environ.copy()
        child_env["PYTHONIOENCODING"] = "utf-8"
        child_env["PYTHONUTF8"] = "1"
        # Internal marker from PowerShell is only enabled for this TUI consumer.
        child_env["EPLUS_TUI"] = "1"
        if self._cancel_requested:
            return -1
        if os.name == "nt" and (self.current_step == 1 or "--expected-device" in command):
            adb = locate_adb()
            if adb:
                child_env["ADB_PATH"] = adb
        options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
                   if os.name == "nt" else {"start_new_session": True})
        with subprocess.Popen(
            command, cwd=self.repo, env=child_env, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, stdin=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace", bufsize=1, **options
        ) as child:
            self._child = child
            if self._cancel_requested and child.poll() is None:
                try:
                    if os.name == "nt":
                        child.terminate()
                    else:
                        os.killpg(child.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
            if child.stdout:
                for line in child.stdout:
                    try:
                        self.call_from_thread(self._received, line.rstrip("\r\n"))
                    except RuntimeError:
                        return -1
            return child.wait()

    @work(thread=True, exclusive=True)
    def run_stage(self, step: int) -> None:
        try:
            if not self.native_mode and needs_setup():
                self.call_from_thread(self._set_status, "Setting up...")
                self.call_from_thread(self._set_message,
                                      "Preparing Frida and ADB. You do not need a separate setup command.")
                setup = self.repo / "setup_env.py"
                if not setup.is_file():
                    raise FileNotFoundError("setup_env.py is missing from the project directory")
                setup_code = self._execute([sys.executable, str(setup)])
                if self._cancel_requested:
                    self.call_from_thread(self._finished, step, Outcome("cancelled", "Check stopped", "Cancelled read-only check."), None)
                    return
                if setup_code != 0:
                    self.call_from_thread(
                        self._finished, step,
                        Outcome("setup_failed", "Setup did not finish",
                                "Open Debug, check the setup issue, then retry. No checkout was started."),
                        None)
                    return

            # Never treat a report from setup or a previous invocation as the
            # outcome of the selected step.
            if self._cancel_requested:
                self.call_from_thread(self._finished, step, Outcome("cancelled", "Check stopped", "Cancelled read-only check."), None)
                return
            started = time.time()
            command = command_for_step(
                step, self.repo,
                account=self._history_account if step >= 2 else self._selected_account or self._offer_ready_account,
                device=self._run_checkout_device if step >= 2 else None)
            paid = step >= 2
            if paid and ("--expected-device" not in command or "--expected-account" not in command):
                self.call_from_thread(
                    self._finished, step,
                    Outcome("account_unverified", "Choose a Play account and device",
                            "Select the intended account and check the Android device before checkout."), None)
                return
            if self.linux_mode or "--catalog-only" in command or paid:
                # The bridge and Windows catalog publish an invocation-local result.
                with TemporaryDirectory(prefix="eplus-dashboard-") as directory:
                    result_file = Path(directory) / "result.json"
                    return_code = self._execute([*command, "--result-file", str(result_file)])
                    report = None
                    if return_code == 0 and step > 0 and not self._cancel_requested:
                        try:
                            data = json.loads(result_file.read_text(encoding="utf-8"))
                            if (isinstance(data, dict) and isinstance(data.get("status"), str)
                                    and (not paid or data.get("stage") == STAGES[step].offer)):
                                report = data
                        except (OSError, ValueError):
                            pass
            else:
                return_code = self._execute(command)
                report = read_fresh_report(self.repo / "ultra0-report", step, started,
                                           expected_account=self._verified_account)
            if self.linux_mode:
                try:
                    connection = poll_connection()
                except (OSError, RuntimeError, subprocess.SubprocessError):
                    connection = ConnectionStatus("adb_error")
                # Match only the transport that actually produced this
                # invocation's report; a later poll is not proof of origin.
                binding = report.pop("device_binding", "") if report else ""
                if step >= 2 and self._offer_ready_device:
                    binding = hashlib.sha256(self._offer_ready_device.encode("utf-8")).hexdigest()
                self.call_from_thread(self._remember_linux_transport, connection, binding)
            if self._cancel_requested:
                self.call_from_thread(self._finished, step, Outcome("cancelled", "Check stopped", "Cancelled read-only check."), None)
                return
            result = outcome_for_stage(step, return_code, report)
            if return_code != 0 or result.code in ("missing_report", "tool_error"):
                result = cli_issue_outcome(list(self._run_output), step) or result
            self.call_from_thread(self._finished, step, result, report)
        except Exception as error:
            # Keep a safe, concrete failure category in the debug log,
            # even when a subprocess could not start and produced no output.
            diagnostic = safe_launch_diagnostic(error)
            self.call_from_thread(self._record_internal_diagnostic, diagnostic)
            result = Outcome("exception", "Could not start the selected step",
                             "Check Python, ADB and the Android connection. Open technical "
                             "details if needed; verify Google Play before retrying payments.")
            self.call_from_thread(self._finished, step, result, None)
        finally:
            self._child = None

    def _remember_linux_transport(self, result: ConnectionStatus, binding: str = "") -> None:
        # Only accept the uniquely connected transport if the private
        # invocation report binds it to the actual Step 1 device.
        self._connection_state = result
        self._checked_device = None
        if result.state == "connected" and len(result.devices) == 1 and binding:
            serial = result.devices[0]
            if hashlib.sha256(serial.encode("utf-8")).hexdigest() == binding:
                self._checked_device = serial

    def _record_internal_diagnostic(self, diagnostic: str) -> None:
        # Do not add to _run_output: protocol parsing only accepts child output.
        self._last_output.append(diagnostic)
        if self.debug_visible:
            self.query_one("#debug_log", RichLog).write(diagnostic, scroll_end=True)

    def _received(self, line: str) -> None:
        if not line:
            return
        if line.strip() == "EPLUS_PLAN_A_REVIEW":
            if self.busy and self.current_step in (2, 3, 4):
                self._manual_reply = "y\n"
                if self._stop_after_step:
                    self._reply_to_child("n\n")
                else:
                    button = self.query_one("#manual", Button)
                    button.label = "Check subscription"
                    button.display = True
                    button.disabled = False
                    self._set_status("Review the Google Play checkout")
                    self._set_message("Review the account, charges and renewal in Google Play. "
                                      "After completing the change, click Check subscription.")
            return
        if line.strip() == "EPLUS_STAGE_DONE:0":
            if self.busy:
                self._environment_checked = True
                self._set_workflow(0, "done")
            return
        checkout_review = {
            "EPLUS_CHECKOUT_REVIEW:submitted": "Checkout submitted. Verify the subscription in Google Play.",
            "EPLUS_CHECKOUT_REVIEW:unconfirmed": "Toolkit could not confirm the checkout. Review it in Google Play.",
        }.get(line.strip())
        if checkout_review is not None:
            if self.busy and self.current_step is not None and self.current_step >= 2:
                self._last_activity_at = time.monotonic()
                self._set_status(checkout_review)
                self._set_message("Waiting for the tool to finish. If Google Play already shows payment, do not run this step again.")
                if not self._stop_after_step:
                    self._set_activity(checkout_review)
            return
        # Keep the original marker for the parser, but never print raw
        # EPLUS_ISSUE codes in the visible RichLog, even when Debug is open.
        visible_line = redact_diagnostic(readable_issue_line(line), self._checked_device, source=line)
        self._last_output.append(visible_line)
        self._run_output.append(line)
        self._last_activity_at = time.monotonic()
        lower = line.lower()
        if "restarting google one before querying offers" in lower:
            phase = "Restarting Google One before querying offers..."
        elif "frida" in lower or "setup" in lower:
            phase = "Preparing Android tools..."
        elif "adb" in lower or "device" in lower:
            phase = "Checking Android device..."
        elif "offer" in lower or "billing" in lower or "google one" in lower:
            phase = "Checking available offers..."
        elif "account" in lower or "play store" in lower:
            phase = "Checking Google Play account..."
        else:
            phase = "Process responding. Details available in technical log."
        if not (self._stop_after_step and self.current_step not in (0, 1)):
            self._set_activity(phase)
        if self.debug_visible:
            self.query_one("#debug_log", RichLog).write(visible_line, scroll_end=True)
        if re.search(r"Action required:|Press Enter to continue", line, re.I):
            self._manual_reply = "\n"
            btn = self.query_one("#manual", Button)
            btn.label = "Completed"
            btn.display = True
            btn.disabled = False
            self._set_message("Complete the requested action on Android, then click Completed.")
        if self.linux_mode:
            if line == "Android device connected.":
                self.query_one("#device", Static).update("Device  •  ADB Connected")
            elif line == "Google Play account verified.":
                self.query_one("#account", Static).update("Account  •  Verified by offer check")
            elif line == "Google Play account could not be verified.":
                self.query_one("#account", Static).update("Account  •  Unverified")
            # The Linux stage adapter emits only categorized progress, not
            # raw device/account identities or untrusted Android output.
            return
        selected_device = re.search(
            r"\b(?:Connected ADB device:|Device)\s+([A-Za-z0-9._:/-]{1,90})\s*$", line
        )
        if selected_device:
            self._checked_device = selected_device.group(1)
            if self._detected_account_device and self._detected_account_device != self._checked_device:
                self._detected_account_device = None
                self._detected_account_hint = None
                if self.busy and self.current_step == 1 and not self._verified_account:
                    self._display_step_one_account(checking=True)
            card = self.query_one("#device", Static)
            card.update("Device  •  Android connected (ADB)")
            card.tooltip = "Android connected (ADB)"
        android = re.fullmatch(
            r"\s*Android\s+([A-Za-z0-9._-]{1,16}) \(SDK ([0-9]{1,4})\), ABI ([A-Za-z0-9_-]{1,24})\s*",
            line,
        )
        if android and self._checked_device:
            release, sdk, abi = android.groups()
            details = f"Android {release} · SDK {sdk} · {abi}"
            card = self.query_one("#device", Static)
            card.update(details)
            card.tooltip = details
        # Trust only the structured PowerShell "Account <email>" status line,
        # not arbitrary log messages containing an email address.
        account = re.match(
            r"^\s*Account\s+([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})\s*$",
            line,
        )
        if account:
            self._verified_account = account.group(1).lower()
            if self._checked_device:
                self._detected_account_device = self._checked_device
                self._detected_account_hint = mask_email(self._verified_account)
            self.query_one("#account", Static).update(
                "Account  •  " + escape(mask_email(self._verified_account))
            )

    def _finished(self, step: int, outcome: Outcome, report: dict | None) -> None:
        catalog_only = step == 1 and (report or {}).get("account_binding_verified") is False
        self.busy = False
        self._manual_reply = None
        self.query_one("#reload", Button).disabled = False
        self.query_one("#run", Button).remove_class("checking")
        self.query_one("#refresh_offers", Button).disabled = False
        history_account = self._history_account
        if step == 1:
            history_account = str((report or {}).get("detected_play_account") or "") or history_account
            if self._environment_checked:
                self._save_history(history_account, 0, "environment_ok")
        self._save_history(history_account, step, outcome.code)
        if self._environment_checked:
            self._set_workflow(0, "done")
        if step == 1:
            self._offer_report = report
            # Step 1's fresh report is the only initial discovery source.
            # Never infer eligibility from any listed offer or price.
            detected = str((report or {}).get("detected_play_account") or "").strip().lower()
            verified = (self._verified_account or "").strip().lower()
            offers = (report or {}).get("offers")
            if self.linux_mode:
                # Linux publishes no raw email or device serial in its result.
                # The private report binding is checked against the later poll.
                # The bridge validates an explicitly selected account against
                # the Step 1 Play listing; it repeats live lookup before billing.
                selected = (self._selected_account or "").strip().lower()
                self._offer_check_ready = bool(
                    not catalog_only and outcome.code == "listed" and isinstance(offers, list) and offers
                    and selected and self._checked_device and self._connection_state
                    and self._connection_state.state == "connected"
                    and len(self._connection_state.devices) == 1
                )
                self._verified_account = selected if self._offer_check_ready else None
            else:
                self._offer_check_ready = bool(
                    not catalog_only and outcome.code == "listed" and isinstance(offers, list) and offers
                    and verified and (not detected or detected == verified)
                    and (not self._selected_account or self._selected_account == verified)
                    and self._checked_device
                )
            self._offer_ready_device = self._checked_device if self._offer_check_ready else None
            self._offer_ready_account = (
                (self._selected_account or "").strip().lower() if self.linux_mode else verified
            ) if self._offer_check_ready else None
            if self._offer_ready_device:
                # The Stage 1 transport is authoritative; the previous idle
                # poll may describe a different device from before the check.
                self._connection_state = ConnectionStatus("connected", (self._offer_ready_device,))
        elif step == 0:
            self._offer_check_ready = False
            self._offer_ready_device = None
            self._offer_ready_account = None
        elif step >= 2:
            # The catalogue's cached identity is informational. Paid runs
            # still require a verified account/device and a separate approval.
            account_changed = bool(
                self._verified_account and self._offer_ready_account
                and self._verified_account != self._offer_ready_account
            )
            device_changed = bool(
                self._checked_device and self._offer_ready_device
                and self._checked_device != self._offer_ready_device
            )
            identity_invalid = outcome.code in (
                "account_mismatch", "account_unavailable", "account_unverified",
                "wrong_account", "play_account_switch_failed",
                "device_missing", "device_mismatch", "device_ambiguous", "adb_missing",
            )
            if account_changed or device_changed or identity_invalid:
                # Only a known account/device problem revokes the read-only
                # selection gate. Idle ADB monitoring also revokes it if the
                # previously checked device disconnects.
                self._offer_check_ready = False
                self._offer_ready_device = None
                self._offer_ready_account = None
        self._last_outcome = outcome
        self.query_one("#manual", Button).display = False
        self.query_one("#manual", Button).disabled = True
        for selector in ("#stack_pro_step", "#stack_pro_label", "#settings_environment"):
            self.query_one(selector).disabled = False
        self.query_one("#quickstart", Button).remove_class("checking")
        self.query_one("#choose_account", Button).disabled = self._accounts_loading
        self.query_one("#quickstart", Button).disabled = False
        self.query_one("#quickstart", Button).label = "Check Device & Offers"
        self.query_one("#diagnose", Button).disabled = False
        self.query_one("#run", Button).disabled = False
        self.query_one("#sequence", Button).disabled = False
        self.query_one("#step", Select).disabled = False
        self._update_run_mode()
        self.query_one("#stop", Button).disabled = True
        self.query_one("#stop", Button).display = False
        self._sync_stop_button()
        self.query_one("#exit", Button).disabled = False
        self._started_at = None
        self._set_activity("")
        self.query_one("#status_panel").scroll_home(animate=False)
        self._set_workflow(step, "done" if outcome.code in ("listed", "environment_ok") else "review")
        self._set_status(outcome.title)
        instruction = outcome.instruction
        if catalog_only and outcome.code == "listed":
            instruction += " You can choose an Ultra step. The Play account is checked before checkout."
        elif step == 1 and outcome.code == "listed" and not self._offer_check_ready:
            instruction += (" Offer browsing does not verify eligibility. The active "
                            "Play account and device will be checked before checkout.")
        elif step == 1 and self._offer_check_ready:
            instruction += " Review the observed offers before selecting an Ultra step."
        if outcome.code in ("tool_error", "exception", "missing_report", "setup_failed"):
            # Never echo arbitrary child-process lines on the main status screen:
            # they can contain internal codes, local paths or private account data.
            instruction += " Open Debug for troubleshooting."
        self._set_message(instruction)
        if step == 1:
            self.query_one("#step_result", Static).update(report_summary(report))
            if not self.linux_mode and not self._verified_account:
                self._display_step_one_account(checking=False)
            if isinstance(report, dict):
                self._render_offer_catalog()
            if self.macos_mode and isinstance(report, dict):
                detected = report.get("detected_play_account")
                if isinstance(detected, str) and detected:
                    self.query_one("#account", Static).update(
                        "Account  •  " + escape(mask_email(detected))
                    )
        if outcome.can_review and self.sequence and step < 4 and not self._stop_after_step:
            self.query_one("#next", Button).disabled = False
            self.query_one("#next", Button).display = True
            self.query_one("#quickstart", Button).display = False
        else:
            self.query_one("#next", Button).disabled = True
            self.query_one("#next", Button).display = False
            self.query_one("#quickstart", Button).display = True
            self.sequence = False
        if self._exit_after_step:
            self.exit()
            return
        if step == 1 and outcome.code == "listed":
            self.push_screen(SetupNotice(outcome.title if catalog_only else "Review the offer check", instruction))
            return
        if outcome.code in ("plan_a_initial_required", "plan_a_add_ultra_required"):
            self.push_screen(SetupNotice(outcome.title, instruction))
            return
        if step <= 1 and outcome.code not in ("listed", "environment_ok", "cancelled"):
            # Step 0/1 errors are always actionable for non-technical users,
            # including unknown setup failures and newly added engine codes.
            if outcome.code == "app_missing":
                self.push_screen(MissingAppNotice(outcome.title, outcome.instruction, self._checked_device or ""))
            else:
                self.push_screen(SetupNotice(outcome.title, outcome.instruction))
            return
        if outcome.code in ("checkout_requested", "plan_a_review"):
            self.notify("Review the actual subscription in Google Play.", severity="warning")
        elif outcome.code not in ("listed", "environment_ok", "cancelled"):
            self.notify("Step stopped; check Google Play charges and subscription status "
                        "before a manual retry.", severity="warning")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ePlus AI Toolkit Textual frontend")
    parser.add_argument("--step", type=int)
    parser.add_argument("--sequence", action="store_true")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args(argv)
    linux = sys.platform == "linux"
    default_step = 2 if linux and args.sequence else 1
    try:
        selected = validate_step(default_step if args.step is None else args.step)
    except ValueError as exc:
        parser.error(str(exc))
    GoogleAITUI(repo=Path(__file__).resolve().parent, selected_step=selected,
                start_sequence=args.sequence, initial_debug=args.debug,
                show_advanced=linux and (args.step is not None or args.sequence),
                startup_probe=True,
                # Open on Pro by default; an explicit --step/--sequence keeps its own tab.
                initial_tab="settings" if args.step is not None or args.sequence else "pro").run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
