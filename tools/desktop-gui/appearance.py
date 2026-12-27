"""Appearance preference for the desktop monitor: modes, palettes and one tiny file.

Nothing here imports GTK, so the rules run in tests on every platform. The window
turns a mode into a palette and a stylesheet. The saved file holds one validated
word per user account and is never read for any other purpose.
"""

import json
import os
from pathlib import Path
from string import Template
import sys
import tempfile

from i18n import N_

MODES = ("system", "light", "dark")
LABELS = {"system": N_("System"), "light": N_("Light"), "dark": N_("Dark")}
DEFAULT_MODE = "dark"
FILE_NAME = "gui.json"
MAX_FILE_BYTES = 4096
CONFIG_ENV = "DNSP_GUI_CONFIG_DIR"

# Text pairs are checked for at least 4.5:1 contrast and chart or focus colors
# for at least 3:1 in tests/test_gui_settings.py.
PALETTES = {
    "dark": {
        "bg": "#101318",
        "surface": "#1b2029",
        "control": "#262d37",
        "control_hover": "#333e4a",
        "border": "#2b323d",
        "border_strong": "#39424f",
        "text": "#edf2f9",
        "muted": "#a8b5c6",
        "accent": "#6be6bc",
        "accent_hover": "#9ff3d6",
        "accent_fg": "#0f2821",
        "warn": "#f6bf5d",
        "danger": "#ff8a97",
    },
    "light": {
        "bg": "#f3f5f8",
        "surface": "#ffffff",
        "control": "#eef1f5",
        "control_hover": "#e2e7ee",
        "border": "#d6dce4",
        "border_strong": "#c3ccd7",
        "text": "#18202b",
        "muted": "#546173",
        "accent": "#0b7d5c",
        "accent_hover": "#096a4e",
        "accent_fg": "#ffffff",
        "warn": "#9a5b00",
        "danger": "#c0283e",
    },
}

STYLESHEET = Template(
    """
window.dnsp-themed { background-color: $bg; color: $text; }
window.dnsp-themed headerbar {
    background-color: $surface;
    background-image: none;
    color: $text;
    border-bottom: 1px solid $border;
    box-shadow: none;
}
window.dnsp-themed .dim-label { color: $muted; opacity: 1; }
window.dnsp-themed .warning { color: $warn; }
window.dnsp-themed .title-2 { font-size: 26px; font-weight: 700; }
window.dnsp-themed .title-3 { font-size: 15px; font-weight: 700; }
window.dnsp-themed .metric { font-variant-numeric: tabular-nums; }
window.dnsp-themed .metric-card,
window.dnsp-themed .info-panel {
    padding: 16px;
    background-color: $surface;
    border: 1px solid $border;
    border-radius: 12px;
    box-shadow: none;
}
window.dnsp-themed .metric-card {
    padding: 14px 16px;
    transition: background-color 700ms ease-out, border-color 700ms ease-out;
}
window.dnsp-themed .metric-card.flash {
    background-color: alpha($accent, 0.14);
    border-color: $accent;
    transition-duration: 60ms;
}
window.dnsp-themed .section-heading { font-size: 14px; font-weight: 700; }
window.dnsp-themed .section-rule { margin-top: 2px; margin-bottom: 2px; }
window.dnsp-themed separator { background-color: $border; min-height: 1px; }
window.dnsp-themed .stale { opacity: 0.72; }

window.dnsp-themed .state-pill {
    padding: 3px 10px;
    border: 1px solid $border_strong;
    border-radius: 999px;
    color: $muted;
    font-size: 11px;
    font-weight: 800;
}
window.dnsp-themed .state-pill.live {
    background-color: $accent;
    border-color: $accent;
    color: $accent_fg;
}
window.dnsp-themed .state-pill.stale,
window.dnsp-themed .state-pill.demo {
    background-color: alpha($warn, 0.14);
    border-color: $warn;
    color: $warn;
}
window.dnsp-themed .state-pill.disconnected {
    background-color: alpha($danger, 0.14);
    border-color: $danger;
    color: $danger;
}

window.dnsp-themed notebook > header {
    background-color: $bg;
    border-color: $border;
    box-shadow: none;
}
window.dnsp-themed notebook > header > tabs > tab {
    padding: 8px 14px;
    background-image: none;
    border-radius: 8px 8px 0 0;
    box-shadow: none;
    color: $muted;
}
window.dnsp-themed notebook > header > tabs > tab:hover {
    background-color: $control;
    color: $text;
}
window.dnsp-themed notebook > header > tabs > tab:checked {
    background-color: $surface;
    box-shadow: inset 0 -2px $accent;
    color: $text;
}
window.dnsp-themed notebook > stack { background-color: $bg; }
window.dnsp-themed scrolledwindow,
window.dnsp-themed viewport { background-color: transparent; }

window.dnsp-themed button:not(.titlebutton) {
    padding: 6px 12px;
    background-color: $control;
    background-image: none;
    border: 1px solid $border_strong;
    border-radius: 8px;
    box-shadow: none;
    color: $text;
    text-shadow: none;
    transition: background-color 120ms ease-out, border-color 120ms ease-out;
}
window.dnsp-themed button:not(.titlebutton):hover {
    background-color: $control_hover;
    border-color: $accent;
}
window.dnsp-themed button:not(.titlebutton):checked,
window.dnsp-themed button:not(.titlebutton):active {
    background-color: $accent;
    border-color: $accent;
    color: $accent_fg;
}
window.dnsp-themed button:not(.titlebutton):disabled { opacity: 0.5; }
window.dnsp-themed button.suggested-action {
    background-color: $accent;
    border-color: $accent;
    color: $accent_fg;
    font-weight: 700;
}
window.dnsp-themed button.suggested-action:hover { background-color: $accent_hover; }
window.dnsp-themed spinbutton button {
    padding: 4px 8px;
    background-color: transparent;
    border: none;
    border-radius: 0;
}

window.dnsp-themed entry,
window.dnsp-themed spinbutton,
window.dnsp-themed textview,
window.dnsp-themed textview text {
    background-color: $control;
    background-image: none;
    border-color: $border_strong;
    box-shadow: none;
    color: $text;
}
window.dnsp-themed entry:focus-within,
window.dnsp-themed spinbutton:focus-within { border-color: $accent; }
window.dnsp-themed selection { background-color: $accent; color: $accent_fg; }
window.dnsp-themed check {
    background-color: $control;
    background-image: none;
    border: 1px solid $border_strong;
    box-shadow: none;
    color: $accent_fg;
}
window.dnsp-themed check:checked { background-color: $accent; border-color: $accent; }

window.dnsp-themed popover > contents {
    background-color: $surface;
    border: 1px solid $border_strong;
    border-radius: 10px;
    color: $text;
}
window.dnsp-themed popover listview { background-color: transparent; color: $text; }
window.dnsp-themed popover listview > row { padding: 6px 10px; border-radius: 6px; }
window.dnsp-themed popover listview > row:hover { background-color: $control_hover; }
window.dnsp-themed popover listview > row:selected {
    background-color: $accent;
    color: $accent_fg;
}
tooltip.background {
    background-color: $surface;
    border: 1px solid $border_strong;
    border-radius: 8px;
    color: $text;
}
"""
)


def normalize(mode):
    """Return a supported mode word, or None for anything else."""
    if isinstance(mode, str) and mode in MODES:
        return mode
    return None


def resolve(mode, system_dark):
    """Choose the palette for a saved mode and the system's current preference."""
    mode = normalize(mode) or DEFAULT_MODE
    if mode == "system":
        return "dark" if system_dark else "light"
    return mode


def stylesheet(variant):
    return STYLESHEET.substitute(PALETTES[variant])


def rgb(color):
    """Convert #rrggbb to cairo's 0..1 floats."""
    return tuple(int(color[index : index + 2], 16) / 255 for index in (1, 3, 5))


def chart_accent(variant):
    return rgb(PALETTES[variant]["accent"])


def luminance(color):
    def channel(value):
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(value) for value in rgb(color))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first, second):
    """WCAG 2 contrast between two #rrggbb colors."""
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def config_directory(environ=None, platform=None):
    """Per-user directory for the one preference file."""
    environ = os.environ if environ is None else environ
    override = environ.get(CONFIG_ENV)
    if override:
        return Path(override)
    platform = sys.platform if platform is None else platform
    if platform.startswith("win"):
        base = environ.get("APPDATA")
        return (
            Path(base) if base else Path.home() / "AppData" / "Roaming"
        ) / "DNSProxy"
    if platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "DNSProxy"
    base = environ.get("XDG_CONFIG_HOME")
    if not base or not os.path.isabs(base):
        base = str(Path.home() / ".config")
    return Path(base) / "dnsproxy"


def read_settings(directory=None):
    """Read the saved object; a missing, oversized or malformed file is empty."""
    path = Path(directory or config_directory()) / FILE_NAME
    try:
        with path.open("rb") as stream:
            data = stream.read(MAX_FILE_BYTES + 1)
        if len(data) > MAX_FILE_BYTES:
            return {}
        value = json.loads(data.decode("utf-8"))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def load_mode(directory=None):
    return normalize(read_settings(directory).get("appearance")) or DEFAULT_MODE


def save_mode(mode, directory=None):
    """Replace the file atomically. Return False if the choice could not be kept."""
    mode = normalize(mode)
    if mode is None:
        return False
    directory = Path(directory or config_directory())
    try:
        values = read_settings(directory)
        values["appearance"] = mode
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(
            prefix=FILE_NAME + ".", suffix=".tmp", dir=directory
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                json.dump(values, stream)
                stream.write("\n")
            os.replace(name, directory / FILE_NAME)
        except BaseException:
            try:
                os.unlink(name)
            except OSError:
                pass
            raise
    except (OSError, ValueError):
        return False
    return True
