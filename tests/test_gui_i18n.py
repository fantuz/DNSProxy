"""Check the desktop monitor's translations without GTK.

English text is the key. Each language is a module, ``strings_<language>.py``,
with blocks of two lines: the English text, then its translation. These tests
read the monitor's sources and check that

- the monitor, its catalog modules and the Mac app name the same languages,
- every catalog has exactly the texts the monitor marks with tr() or N_(),
  with the same values, numbers, technical terms and closing punctuation,
- English output is unchanged, and
- no text reaches a GTK widget without going through tr().

They cannot judge the quality of a translation.
"""

import ast
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUI_SOURCE = Path(os.environ.get("DNSP_GUI_SOURCE", ROOT / "tools/desktop-gui"))
sys.path.insert(0, str(GUI_SOURCE))

import i18n  # noqa: E402

# Names that stay as written in every language.
TERMS = [
    "::1",
    "HTTP/1",
    "HTTP/2",
    "HTTP/3",
    "HTTPS",
    "DNS",
    "TCP",
    "UDP",
    "EDNS",
    "ECS",
    "IPv4",
    "IPv6",
    "CA",
    "PID",
    "JSON",
    "libcurl",
    "macOS",
    "DNSProxy",
    "p50",
    "p95",
    "p99",
    "URL",
    "IP",
    "TLS",
    "(ms)",
    "·",
    "%",
    "--pid",
    "--metrics-port",
    "--blocklist",
    "--ca-file",
    "dnsp-modern",
    "-m PORT",
    "/metrics",
    "NOERROR",
    "NXDOMAIN",
    "SERVFAIL",
    "REFUSED",
    "FORMERR",
    "NOTIMP",
    "BADVERS",
    "refused",
    "nxdomain",
    "nodata",
    "null",
    "ADDRESS",
    "PREFIX",
    "EXE",
    "GTK",
    "QPS",
    "DoH",
    "Windows",
    "127.0.0.1:PORT",
    "○",
    "—",
]
# Unit symbols that a language writes in its own script.
UNITS = {"ru": {"(ms)": "(мс)"}, "zh-Hans": {"(ms)": "（毫秒）"}}
STOPS = ".。"
# Widget calls whose arguments are shown to the user.
LABEL_WIDGETS = {
    "Gtk.Button",
    "Gtk.CheckButton",
    "Gtk.ToggleButton",
    "Gtk.Expander",
    "Gtk.Label",
}
TEXT_METHODS = {"set_text", "set_tooltip_text", "set_placeholder_text", "set_label"}
LIST_CALLS = {"Gtk.DropDown.new_from_strings", "Gtk.StringList.new"}
# Protocol names, unit suffixes and the metrics address are shown as written.
PLAIN = {"UDP", "TCP", " MiB", "/metrics · "}


def sources():
    return sorted(
        path
        for path in GUI_SOURCE.glob("*.py")
        if not path.name.startswith("strings_") and path.name != "i18n.py"
    )


def marked_texts():
    """Every text inside tr("…") or N_("…"), with the place it was found."""
    found = {}
    for path in sources():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in ("tr", "N_")
                and node.args
            ):
                for inner in ast.walk(node.args[0]):
                    if isinstance(inner, ast.Call) and inner is not node.args[0]:
                        break
                    if isinstance(inner, ast.Constant) and isinstance(inner.value, str):
                        found.setdefault(inner.value, f"{path.name}:{inner.lineno}")
    return found


def problems(key, text, language):
    """What a translation lost or changed that must stay as in the English text."""
    if not text or text != text.strip() or "\\" in text or '"""' in text:
        return ["empty, padded or unsafe"]
    found = []
    if sorted(re.findall(r"\{\d+\}", key)) != sorted(re.findall(r"\{\d+\}", text)):
        found.append("placeholders differ")
    for number in re.findall(r"\d+(?:\.\d+)*", re.sub(r"\{\d+\}", "", key)):
        if number not in text:
            found.append(f"number {number} missing")
    for term in TERMS:
        wanted = UNITS.get(language, {}).get(term, term)
        pattern = r"(?<![A-Za-z])" + re.escape(term) + r"(?![a-z])"
        if re.search(pattern, key) and wanted not in text:
            found.append(f"{wanted} missing")
    if key.endswith("…") != text.endswith("…"):
        found.append("ellipsis differs")
    if (key[-1] in STOPS) != (text[-1] in STOPS):
        found.append("final stop differs")
    if key.count("·") != text.count("·"):
        found.append("separators differ")
    return found


def unmarked_widget_texts(path):
    """Text given straight to a GTK widget, outside tr()."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node

    def shown(node):
        child, parent = node, parents.get(node)
        while parent is not None:
            if isinstance(parent, ast.Call):
                name = ast.unparse(parent.func)
                if name in ("tr", "N_") or child is parent.func:
                    return False
                keyword = child.arg if isinstance(child, ast.keyword) else None
                position = parent.args.index(child) if child in parent.args else None
                if name == "self.label":
                    return position == 0
                if name in LIST_CALLS:
                    return True
                if name == "Gtk.FileChooserNative.new":
                    return position in (0, 3, 4)
                if name in LABEL_WIDGETS or name == "super().__init__":
                    return keyword in ("label", "title")
                if name.rsplit(".", 1)[-1] in TEXT_METHODS:
                    return not (name == "self.set_label" and position != 1)
                return False
            passes = (ast.Tuple, ast.List, ast.IfExp, ast.BoolOp, ast.keyword)
            if not isinstance(parent, passes + (ast.JoinedStr, ast.BinOp)):
                return False
            child, parent = parent, parents.get(parent)
        return False

    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            words = re.search(r"[^\W\d_]{2,}", node.value)
            if words and node.value not in PLAIN and shown(node):
                found.append(f"{path.name}:{node.lineno}: {node.value[:50]}")
    return found


class Languages(unittest.TestCase):
    def test_the_monitor_its_catalogs_and_the_mac_app_name_the_same_languages(self):
        self.assertEqual(i18n.LANGUAGES[0], "en")
        self.assertEqual(len(i18n.LANGUAGES), len(set(i18n.LANGUAGES)))
        modules = sorted(path.stem for path in GUI_SOURCE.glob("strings_*.py"))
        expected = sorted(
            "strings_" + name.replace("-", "_").lower() for name in i18n.LANGUAGES[1:]
        )
        self.assertEqual(modules, expected)
        swift = ROOT / "tools/native-macos/Localization.swift"
        if swift.is_file():
            listed = re.search(r"static let languages = \[(.*?)\]", swift.read_text())
            names = re.findall(r'"([^"]+)"', listed.group(1))
            self.assertEqual(tuple(names), i18n.LANGUAGES)

    def test_locale_names_select_a_language(self):
        cases = {
            "de_CH.UTF-8": "de",
            "fr_FR": "fr",
            "it-CH": "it",
            "es_MX.utf8": "es",
            "zh_CN.UTF-8": "zh-Hans",
            "zh-Hans-SG": "zh-Hans",
            "zh_TW": None,
            "zh-Hant-HK": None,
            "tr_TR": "tr",
            "ru_RU.KOI8-R": "ru",
            "ja_JP.eucJP": "ja",
            "el_GR@euro": "el",
            "pt_BR": None,
            "C": None,
            "POSIX": None,
            "": None,
        }
        for name, language in cases.items():
            with self.subTest(name=name):
                self.assertEqual(i18n.match(name), language)

    def test_the_environment_and_an_override_choose_the_language(self):
        detect = i18n.detect
        self.assertEqual(detect({}, "linux"), "en")
        self.assertEqual(detect({"LANG": "de_DE.UTF-8"}, "linux"), "de")
        self.assertEqual(detect({"LANG": "de_DE.UTF-8", "LC_ALL": "C"}, "linux"), "en")
        ordered = {"LANG": "de_DE.UTF-8", "LANGUAGE": "pt_BR:fr:de"}
        self.assertEqual(detect(ordered, "linux"), "fr")
        english_first = {"LANG": "de_DE.UTF-8", "LANGUAGE": "en_GB:fr"}
        self.assertEqual(detect(english_first, "linux"), "en")
        messages = {"LC_MESSAGES": "tr_TR.UTF-8", "LANG": "en_US.UTF-8"}
        self.assertEqual(detect(messages, "linux"), "tr")
        override = {"LANG": "ru_RU.UTF-8", i18n.OVERRIDE_ENV: "ja"}
        self.assertEqual(detect(override, "linux"), "ja")
        self.assertEqual(detect({i18n.OVERRIDE_ENV: "xx"}, "linux"), "en")
        # Without locale variables, a platform other than Windows stays English.
        self.assertEqual(detect({}, "darwin"), "en")


class Catalogs(unittest.TestCase):
    def test_marked_texts_are_plain_single_lines(self):
        texts = marked_texts()
        self.assertGreater(len(texts), 300)
        for text, place in texts.items():
            with self.subTest(text=text, place=place):
                self.assertEqual(text, text.strip())
                self.assertNotIn("\n", text)
                self.assertNotIn("\\", text)
                indexes = sorted({int(n) for n in re.findall(r"\{(\d+)\}", text)})
                self.assertEqual(indexes, list(range(len(indexes))))

    def test_every_catalog_has_exactly_the_texts_the_monitor_marks(self):
        texts = set(marked_texts())
        for language in i18n.LANGUAGES[1:]:
            with self.subTest(language=language):
                module = __import__("strings_" + language.replace("-", "_").lower())
                blocks = module.TEXT.strip("\n").split("\n\n")
                for block in blocks:
                    self.assertEqual(len(block.split("\n")), 2, block[:60])
                table = i18n.table(language)
                self.assertEqual(len(table), len(blocks), "a text appears twice")
                self.assertEqual(sorted(texts - set(table)), [], "not translated")
                self.assertEqual(sorted(set(table) - texts), [], "no longer used")

    def test_translations_keep_values_numbers_terms_and_punctuation(self):
        for language in i18n.LANGUAGES[1:]:
            for key, text in i18n.table(language).items():
                with self.subTest(language=language, key=key):
                    self.assertEqual(problems(key, text, language), [], text)

    def test_the_checks_notice_a_damaged_translation(self):
        key = "PID {0} · DNS port {1} · metrics {2}"
        good = "PID {0} · port DNS {1} · métriques {2}"
        self.assertEqual(problems(key, good, "fr"), [])
        damaged = (
            (good.replace("{2}", "{1}"), "placeholders differ"),
            (good.replace("DNS", "SND"), "DNS missing"),
            (good.replace(" · ", ", ", 1), "separators differ"),
            (good + ".", "final stop differs"),
            (good + " ", "empty, padded or unsafe"),
            ("", "empty, padded or unsafe"),
        )
        for text, reason in damaged:
            self.assertIn(reason, problems(key, text, "fr"), text)
        limit = "Metrics port must be 1..65535"
        self.assertIn("number 65535 missing", problems(limit, "Port 1..9", "de"))
        self.assertIn("ellipsis differs", problems("Browse…", "Parcourir", "fr"))
        self.assertEqual(problems("Hedge delay (ms)", "Задержка (мс)", "ru"), [])


class Lookups(unittest.TestCase):
    def setUp(self):
        self.addCleanup(i18n.set_language, "en")

    def test_english_text_is_returned_unchanged(self):
        i18n.set_language("en")
        for text in marked_texts():
            self.assertEqual(i18n.tr(text), text)
        self.assertEqual(
            i18n.tr("Sampling every {0} s · Read only", 0.5),
            "Sampling every 0.5 s · Read only",
        )
        self.assertEqual(
            i18n.tr("{0} must be {1}..{2}", "Cache entries", 1, 1024),
            "Cache entries must be 1..1024",
        )
        self.assertEqual(i18n.N_("Service not installed"), "Service not installed")

    def test_each_language_translates_and_fills_values(self):
        words = {
            "fr": "Annuler",
            "de": "Abbrechen",
            "it": "Annulla",
            "es": "Cancelar",
            "zh-Hans": "取消",
            "tr": "Vazgeç",
            "ru": "Отменить",
            "ja": "キャンセル",
            "el": "Ακύρωση",
        }
        self.assertEqual(set(words), set(i18n.LANGUAGES[1:]))
        for language, word in words.items():
            with self.subTest(language=language):
                self.assertEqual(i18n.set_language(language), language)
                self.assertEqual(i18n.tr("Cancel"), word)
                started = i18n.tr("Started PID {0} · waiting for readiness", 4242)
                self.assertIn("4242", started)
                self.assertNotIn("{0}", started)
                self.assertNotEqual(started, "Started PID 4242 · waiting for readiness")
        i18n.set_language("de")
        self.assertEqual(i18n.tr("No such text"), "No such text")
        self.assertEqual(i18n.set_language("xx"), "en")
        self.assertEqual(i18n.tr("Cancel"), "Cancel")

    def test_values_are_filled_once(self):
        self.assertEqual(i18n.fill("{0}{1}", ["{1}", "x"]), "{1}x")
        self.assertEqual(i18n.fill("{2} {", ["a"]), "{2} {")
        self.assertEqual(i18n.fill("{x}{0}", ["a"]), "{x}a")
        self.assertEqual(i18n.fill("{0}", []), "{0}")
        self.assertEqual(i18n.fill("port {0}", [5300]), "port 5300")


class Sources(unittest.TestCase):
    def test_no_text_reaches_a_widget_untranslated(self):
        for name in ("dnsp-gui.py", "settings.py"):
            with self.subTest(source=name):
                self.assertEqual(unmarked_widget_texts(GUI_SOURCE / name), [])

    def test_the_widget_check_notices_plain_text(self):
        source = (GUI_SOURCE / "dnsp-gui.py").read_text(encoding="utf-8")
        plain = source.replace('label=tr("Refresh now")', 'label="Refresh now"', 1)
        self.assertNotEqual(plain, source)
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / "dnsp-gui.py"
            copy.write_text(plain, encoding="utf-8")
            found = unmarked_widget_texts(copy)
        self.assertEqual(len(found), 1)
        self.assertIn("Refresh now", found[0])


if __name__ == "__main__":
    unittest.main()
