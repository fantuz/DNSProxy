"""Grouped startup editor; keeping an endpoint unchanged retains its exact URL.

The interaction follows the MIT-licensed entropy-service desktop options editor
(Copyright 2026 Massimiliano Fantuzzi HB9GUS); DNSProxy validation stays separate.
"""

from dataclasses import replace
import threading

from i18n import N_, language, tr
from launcher import endpoint_host, validate_policy

from monitor import display_value


GROUPS = (
    (
        N_("Local listeners"),
        (
            ("binary", N_("Resolver executable"), "file"),
            ("listen", N_("Listen addresses (up to 8)"), "lines"),
            ("port", N_("DNS port"), "text"),
            ("metrics_port", N_("Metrics port"), "text"),
        ),
        (("metrics", N_("Enable loopback traffic metrics")),),
    ),
    (
        N_("Client access"),
        (
            (
                "allow_clients",
                N_("Allowed client networks (empty serves every source)"),
                "lines",
            ),
            (
                "max_inflight_per_source",
                N_("Request slots per source (1–128)"),
                "text",
            ),
        ),
        (),
    ),
    (
        N_("DoH upstreams"),
        (
            ("upstream", N_("Primary HTTPS URL"), "url"),
            ("bootstrap", N_("Primary bootstrap IPs"), "text"),
            ("backup", N_("Backup HTTPS URL"), "url"),
            ("backup_bootstrap", N_("Backup bootstrap IPs"), "text"),
            ("failover_primary_share", N_("Primary deadline share (1–99%)"), "text"),
            ("hedge_ms", N_("Parallel request delay (ms)"), "text"),
            ("ca_file", N_("Custom CA bundle"), "file"),
        ),
        (
            ("backup_enabled", N_("Enable backup upstream")),
            ("hedge", N_("Delay and race backup requests")),
            ("http3", N_("Prefer HTTP/3 with fallback")),
            ("padding", N_("Pad EDNS requests")),
            ("forward_ecs", N_("Forward client subnet (ECS) to the upstream")),
            ("zero_doh_id", N_("Use transaction ID 0 for eligible DoH requests")),
        ),
    ),
    (
        N_("Cache and filtering"),
        (
            ("cache_entries", N_("Cache entries"), "text"),
            ("serve_stale_seconds", N_("Stale answer window (1–259200 s)"), "text"),
            ("blocklist", N_("Blocklist files (one per line)"), "files"),
            ("allowlist", N_("Allowlist files (one per line)"), "files"),
            (
                "block_response",
                N_("Block response (refused / nxdomain / nodata / null)"),
                "text",
            ),
            ("blocklist_reload_ms", N_("File check interval (ms; 0 disables)"), "text"),
        ),
        (
            ("cache", N_("Enable DNS cache")),
            (
                "serve_stale",
                N_("Answer from expired cache entries when upstreams fail"),
            ),
            ("filtering", N_("Enable domain filtering")),
        ),
    ),
    (
        N_("Connection limits and deadlines"),
        (
            ("max_host_connections", N_("Upstream connections (1–16)"), "text"),
            ("tcp_max_per_source", N_("TCP connections per source (1–128)"), "text"),
            ("tcp_idle_ms", N_("TCP idle timeout (ms)"), "text"),
            ("tcp_io_ms", N_("TCP read/write deadline (ms)"), "text"),
            ("doh_connect_ms", N_("DoH connection deadline (ms)"), "text"),
            ("doh_timeout_ms", N_("DoH total deadline (ms)"), "text"),
            ("udp_reply_max", N_("UDP reply ceiling (512–4096 bytes)"), "text"),
        ),
        (),
    ),
)


def edited_config(config, texts, displayed, checks, edited_pins=()):
    """Apply actual edits without replacing a saved URL with its redacted view."""
    values = {}
    for key, text in texts.items():
        text = text.strip()
        if key in ("upstream", "backup") and text == displayed[key]:
            values[key] = getattr(config, key)
        else:
            values[key] = text
    for endpoint, pin in (("upstream", "bootstrap"), ("backup", "backup_bootstrap")):
        if (
            pin not in edited_pins
            and values[pin] == getattr(config, pin)
            and endpoint_host(values[endpoint])
            != endpoint_host(getattr(config, endpoint))
        ):
            values[pin] = ""
    values.update(checks)
    return replace(config, **values)


def create_settings_window(parent, config, on_apply, Gtk):
    from gi.repository import GLib

    class MultilineField(Gtk.TextView):
        """Retain the entry editing boundary used by native interface tests."""

        def __init__(self):
            super().__init__(hexpand=True)
            self.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
            self.set_top_margin(6)
            self.set_bottom_margin(6)
            self.set_left_margin(6)
            self.set_right_margin(6)

        def get_text(self):
            buffer = self.get_buffer()
            return buffer.get_text(buffer.get_start_iter(), buffer.get_end_iter(), True)

        def set_text(self, text):
            self.get_buffer().set_text(text)

    class SettingsWindow(Gtk.Window):
        def __init__(self):
            super().__init__(
                title=tr("DNSProxy · Resolver options"),
                transient_for=parent,
                modal=True,
                destroy_with_parent=True,
            )
            self.config = config
            self.entries, self.checks, self.controls = {}, {}, {}
            self.displayed = {}
            self.chooser = None
            self.policy_check = None
            self.edited_pins = set()
            self.connect("unmap", lambda *_: self.cancel_check())
            self.set_default_size(760, 720)
            self.set_size_request(480, 400)
            self.set_titlebar(Gtk.HeaderBar())
            self.connect("close-request", self.close_requested)
            body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
            for side in ("top", "bottom", "start", "end"):
                getattr(body, "set_margin_" + side)(16)
            self.set_child(body)
            hint = Gtk.Label(
                label=tr(
                    "Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged."
                ),
                xalign=0,
                wrap=True,
            )
            hint.add_css_class("dim-label")
            body.append(hint)
            form = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
            self.form = form
            scroller = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
            scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            scroller.set_child(form)
            body.append(scroller)
            for title, entries, switches in GROUPS:
                group = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
                group.add_css_class("info-panel")
                heading = Gtk.Label(label=tr(title), xalign=0)
                heading.add_css_class("section-heading")
                group.append(heading)
                grid = Gtk.Grid(column_spacing=16, row_spacing=10, hexpand=True)
                for row, (key, caption, kind) in enumerate(entries):
                    label = Gtk.Label(label=tr(caption), xalign=0, wrap=True)
                    label.set_max_width_chars(23)
                    entry = (
                        MultilineField()
                        if kind in {"lines", "files"}
                        else Gtk.Entry(hexpand=True)
                    )
                    widget = entry
                    if kind in {"lines", "files"}:
                        widget = Gtk.ScrolledWindow(hexpand=True)
                        widget.set_policy(
                            Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC
                        )
                        widget.set_min_content_height(74)
                        widget.set_max_content_height(112)
                        widget.set_child(entry)
                        entry.set_tooltip_text(
                            tr(
                                "One complete file path per line. Spaces are part of the path; Browse appends a file."
                            )
                            if kind == "files"
                            else tr(
                                "One numeric IPv4 or IPv6 address per line; commas are also accepted."
                            )
                        )
                    label.set_mnemonic_widget(entry)
                    grid.attach(label, 0, row, 1, 1)
                    if kind in {"file", "files"}:
                        field = Gtk.Box(spacing=6, hexpand=True)
                        field.append(widget)
                        browse = Gtk.Button(label=tr("Browse…"))
                        browse.connect(
                            "clicked",
                            lambda _button,
                            target=entry,
                            name=caption,
                            append=kind == "files": self.browse(
                                target, name, append=append
                            ),
                        )
                        field.append(browse)
                        grid.attach(field, 1, row, 1, 1)
                    else:
                        grid.attach(widget, 1, row, 1, 1)
                    if kind == "url":
                        entry.set_tooltip_text(
                            tr(
                                "Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL."
                            )
                        )
                    if key == "allow_clients":
                        entry.set_tooltip_text(
                            tr(
                                "One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients."
                            )
                        )
                    if key == "failover_primary_share":
                        entry.set_tooltip_text(
                            tr(
                                "Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt."
                            )
                        )
                    if key in ("bootstrap", "backup_bootstrap"):
                        entry.set_tooltip_text(
                            tr(
                                "Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited."
                            )
                        )
                        entry.connect(
                            "changed",
                            lambda _entry, name=key: self.edited_pins.add(name),
                        )
                    self.entries[key] = self.controls[key] = entry
                group.append(grid)
                for key, caption in switches:
                    check = Gtk.CheckButton(label=tr(caption))
                    group.append(check)
                    self.checks[key] = self.controls[key] = check
                form.append(group)
            self.status_label = Gtk.Label(xalign=0, wrap=True, selectable=True)
            body.append(self.status_label)
            buttons = Gtk.Box(spacing=8)
            reset = self.reset_button = Gtk.Button(label=tr("Reset changes"))
            reset.connect("clicked", lambda *_: self.reset())
            buttons.append(reset)
            buttons.append(Gtk.Box(hexpand=True))
            close = Gtk.Button(label=tr("Close"))
            close.connect("clicked", lambda *_: self.close())
            buttons.append(close)
            self.apply_button = Gtk.Button(label=tr("Validate and apply"))
            self.apply_button.add_css_class("suggested-action")
            self.apply_button.connect("clicked", self.apply)
            buttons.append(self.apply_button)
            body.append(buttons)
            self.reset()

        def reset(self):
            for key, entry in self.entries.items():
                value = str(getattr(self.config, key))
                if key in ("upstream", "backup"):
                    value = display_value("-s", value)
                self.displayed[key] = value
                entry.set_text(value)
            for key, check in self.checks.items():
                check.set_active(getattr(self.config, key))
            self.edited_pins.clear()
            self.status_label.set_text("")

        def draft(self):
            return edited_config(
                self.config,
                {key: entry.get_text() for key, entry in self.entries.items()},
                self.displayed,
                {key: check.get_active() for key, check in self.checks.items()},
                self.edited_pins,
            )

        def cancel_check(self):
            if self.policy_check is not None:
                self.policy_check.set()
                self.policy_check = None
                self.form.set_sensitive(True)
                self.apply_button.set_sensitive(True)
                self.reset_button.set_sensitive(True)

        def finish_apply(self, changed, error=""):
            try:
                if error:
                    raise ValueError(error)
                on_apply(changed)
            except (ValueError, OSError) as failure:
                self.status_label.set_text(tr(str(failure)))
                self.status_label.add_css_class("error")
                return
            self.config = changed
            self.reset()
            self.status_label.remove_css_class("error")
            self.hide()

        def apply(self, *_):
            if self.policy_check is not None:
                return
            try:
                changed = self.draft()
                command = changed.argv(check_blocklists=changed.filtering)
            except (ValueError, OSError) as error:
                self.status_label.set_text(tr(str(error)))
                self.status_label.add_css_class("error")
                return
            if not changed.filtering:
                self.finish_apply(changed)
                return
            cancel = self.policy_check = threading.Event()
            self.form.set_sensitive(False)
            self.apply_button.set_sensitive(False)
            self.reset_button.set_sensitive(False)
            self.status_label.remove_css_class("error")
            self.status_label.set_text(tr("Checking policy files with the resolver…"))

            def finished(error):
                if self.policy_check is cancel:
                    self.cancel_check()
                    self.finish_apply(changed, error)
                return False

            def check():
                error = ""
                try:
                    validate_policy(command, cancel)
                except (ValueError, OSError) as failure:
                    error = str(failure)
                if not cancel.is_set():
                    GLib.idle_add(finished, error)

            threading.Thread(target=check, name="DNSProxy policy validation").start()

        def close_requested(self, *_):
            self.cancel_check()
            self.reset()
            self.hide()
            if self.chooser:
                self.chooser.destroy()
                self.chooser = None
            return True

        def browse(self, target, caption, *, append=False):
            if self.chooser:
                self.chooser.show()
                return
            chooser = Gtk.FileChooserNative.new(
                # English keeps its lowercase caption; other languages keep their own capitals.
                tr(
                    "Select {0}", caption.lower() if language() == "en" else tr(caption)
                ),
                self,
                Gtk.FileChooserAction.OPEN,
                tr("Select"),
                tr("Cancel"),
            )
            self.chooser = chooser

            def selected(dialog, response):
                if response == Gtk.ResponseType.ACCEPT:
                    chosen = dialog.get_file()
                    if chosen and chosen.get_path():
                        path = chosen.get_path()
                        previous = target.get_text().strip()
                        target.set_text(
                            previous + "\n" + path if append and previous else path
                        )
                dialog.destroy()
                self.chooser = None

            chooser.connect("response", selected)
            chooser.show()

    return SettingsWindow()
