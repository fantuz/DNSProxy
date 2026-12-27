"""Translations for the desktop monitor.

English text is the key: ``tr("Start resolver")`` returns the text in the
user's language, or the English text when a language has no entry for it.
Values replace ``{0}``, ``{1}`` and so on. ``N_("…")`` only marks text that
is kept in English where it is written and translated where it is shown.

Each language is one module, ``strings_<language>.py``, whose ``TEXT`` holds
blocks of two lines: the English text, then its translation. The packages
copy every module in this directory, so a language needs no data file.

The command line help, the resolver log, exported reports and rare error
details stay in English.
"""

from __future__ import annotations

import importlib
import os
import sys

LANGUAGES = ("en", "fr", "de", "it", "es", "zh-Hans", "tr", "ru", "ja", "el")
OVERRIDE_ENV = "DNSP_GUI_LANGUAGE"

_tables: dict[str, dict[str, str]] = {}
_language: str | None = None


def N_(text):
    """Mark text for translation without translating it here."""
    return text


def parse(text):
    """Read blocks of two lines, English then translation, separated by a blank line."""
    table = {}
    for block in text.split("\n\n"):
        lines = [line for line in block.split("\n") if line]
        if len(lines) == 2:
            table[lines[0]] = lines[1]
    return table


def match(name):
    """Return the supported language for a locale name such as de_CH.UTF-8, or None."""
    tag = str(name).split(".")[0].split("@")[0].replace("_", "-").strip().lower()
    if not tag or tag in ("c", "posix"):
        return None
    parts = tag.split("-")
    if parts[0] == "zh":
        traditional = "hant" in parts or (
            "hans" not in parts and any(p in parts for p in ("tw", "hk", "mo"))
        )
        return None if traditional else "zh-Hans"
    return parts[0] if parts[0] in LANGUAGES else None


def _windows_languages():
    """The Windows display language, which the POSIX locale variables do not carry."""
    try:
        import ctypes
        import locale

        identifier = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        name = locale.windows_locale.get(identifier)
        return [name] if name else []
    except (AttributeError, ImportError, OSError):
        return []


def detect(environ=None, platform=None):
    """Choose a language from the override, the locale variables, then the system."""
    environ = os.environ if environ is None else environ
    platform = sys.platform if platform is None else platform
    override = environ.get(OVERRIDE_ENV, "")
    if override:
        return match(override) or "en"
    names = [name for name in environ.get("LANGUAGE", "").split(":") if name]
    for variable in ("LC_ALL", "LC_MESSAGES", "LANG"):
        if environ.get(variable):
            names.append(environ[variable])
            break
    if not names and platform == "win32":
        names = _windows_languages()
    for name in names:
        tag = str(name).split(".")[0].lower()
        if tag in ("c", "posix") or tag.startswith("en"):
            return "en"
        found = match(name)
        if found:
            return found
    return "en"


def language():
    global _language
    if _language is None:
        _language = detect()
    return _language


def set_language(name):
    """Use one language for this process. An unknown name selects English."""
    global _language
    _language = match(name or "") or "en"
    return _language


def table(name):
    if name not in _tables:
        entries = {}
        if name != "en" and name in LANGUAGES:
            module = importlib.import_module(
                "strings_" + name.replace("-", "_").lower()
            )
            entries = parse(module.TEXT)
        _tables[name] = entries
    return _tables[name]


def fill(template, values):
    """Replace {0}, {1}… in one pass, so a value is never read as a placeholder."""
    if not values:
        return template
    result = []
    rest = template
    while True:
        start = rest.find("{")
        if start < 0:
            break
        end = rest.find("}", start)
        index = rest[start + 1 : end] if end > start else ""
        if index.isascii() and index.isdigit() and int(index) < len(values):
            result.append(rest[:start] + str(values[int(index)]))
            rest = rest[end + 1 :]
        else:
            result.append(rest[: start + 1])
            rest = rest[start + 1 :]
    result.append(rest)
    return "".join(result)


def tr(text, *values):
    """The text in the current language, with {0}, {1}… replaced by the values."""
    text = str(text)
    return fill(table(language()).get(text, text), values)
