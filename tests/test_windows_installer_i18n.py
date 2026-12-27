"""Check the Windows setup's translations without Windows or Inno Setup.

``packaging/windows/dnsproxy.iss`` lists its languages in ``[Languages]``. Each
entry pairs the wizard texts that ship with the Inno Setup compiler with
DNSProxy's own texts in ``packaging/windows/languages/<code>.isl``. These tests
check that

- the script and the language files name the same languages, in the desktop
  monitor's order,
- every file defines exactly the entries the script reads, with the same
  values, numbers, technical terms and closing punctuation as the English one,
- the English texts that the Windows guide and the installer tests name are
  still the ones the wizard shows, and
- no text meant for a person is left as a literal in the script.

They cannot judge the quality of a translation, and they do not compile the
script. The Windows jobs compile it and open the wizard in each language.
"""

from pathlib import Path
import re
import unicodedata
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "packaging/windows/dnsproxy.iss"
LANGUAGES = ROOT / "packaging/windows/languages"

# The desktop monitor has these two as well. The pinned Inno Setup compiler
# ships no wizard texts for them, so Setup stays in English there.
WITHOUT_WIZARD_TEXTS = {"zh-Hans", "el"}

# Names that stay as written in every language.
TERMS = [
    "Windows PowerShell",
    "Program Files",
    "DNSProxy",
    "Windows",
    "Python",
    "HTTPS",
    "IPv6",
    "(::1)",
    "127.0.0.1",
    "/%1",
    "DNS",
    "GTK",
    "GUI",
    "URL",
    "IP",
]

# A sentence may end with the full stop or colon of its own script.
STOPS = {".": (".", "。"), ":": (":", ":")}

# Literals in [Code] that read like prose but never reach a person: the setup
# log, a WMI query and a command line.
NOT_SHOWN = {
    "-NoProfile -NonInteractive -ExecutionPolicy Bypass -File \"",
    "SELECT * FROM Win32_Process",
    "Service helper ",
    "Service recovery needs attention: ",
}

# Start Menu shortcuts keep their English names. [InstallDelete] and the
# Windows guide refer to them by name, and an upgrade must not leave a second
# set under another name.
SHORTCUTS = {
    "Start DNSProxy in a console",
    "Windows guide",
    "Modify DNSProxy service",
    "Windows Services",
    "Uninstall DNSProxy",
    "DNSProxy desktop",
}

# Check boxes and field labels have one line in the wizard.
ONE_LINE = [
    "ServiceRegister",
    "OptionPort",
    "OptionUpstream",
    "OptionBootstrap",
    "OptionIPv6",
    "OptionAutoStart",
    "OptionStartNow",
    "MetricsPort",
]
ONE_LINE_COLUMNS = 64


def script_text():
    return SCRIPT.read_text(encoding="utf-8")


def section(text, name):
    """Return the lines of one [Section] of the script."""
    lines, inside = [], False
    for line in text.splitlines():
        header = re.fullmatch(r"\[(\w+)\]", line.strip())
        if header:
            inside = header.group(1) == name
        elif inside:
            lines.append(line)
    return lines


def script_languages(text):
    """Return [(code, [messages files])] in the order of [Languages]."""
    found = []
    for line in section(text, "Languages"):
        if not line.strip() or line.lstrip().startswith((";", "#")):
            continue
        entry = re.fullmatch(r'Name: "([^"]+)"; MessagesFile: "([^"]+)"', line)
        if not entry:
            raise AssertionError(f"Unexpected [Languages] line: {line}")
        found.append((entry.group(1), entry.group(2).split(",")))
    return found


def catalog(path):
    """Return the entries of one language file, in order."""
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise AssertionError(f"{path.name} starts with a byte order mark")
    entries, sections = {}, []
    for number, line in enumerate(raw.decode("utf-8").split("\n"), 1):
        where = f"{path.name}:{number}"
        if line != line.rstrip():
            raise AssertionError(f"{where} ends with white space")
        if not line or line.startswith(";"):
            continue
        if line.startswith("["):
            sections.append(line)
            continue
        key, separator, value = line.partition("=")
        if not separator or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", key):
            raise AssertionError(f"{where} is not Name=text")
        if key in entries:
            raise AssertionError(f"{where} defines {key} twice")
        if not value or value != value.strip() or "\t" in value:
            raise AssertionError(f"{where} has an empty or padded text")
        entries[key] = value
    if sections != ["[CustomMessages]"]:
        raise AssertionError(f"{path.name} may only hold [CustomMessages], found {sections}")
    return entries


def catalogs():
    return {path.stem: catalog(path) for path in sorted(LANGUAGES.glob("*.isl"))}


def used_entries(text):
    return re.findall(r"\{cm:(\w+)[,}]", text) + re.findall(r"CustomMessage\('(\w+)'\)", text)


def numbers(text):
    plain = re.sub(r"%\d", " ", text).replace("IPv6", " ")
    return sorted(re.findall(r"\d+(?:\.\d+)*", plain))


def stop(text):
    for kind, marks in STOPS.items():
        if text.endswith(marks):
            return kind
    return ""


def columns(text):
    return sum(2 if unicodedata.east_asian_width(char) in "WF" else 1 for char in text)


def code_literals(text):
    code = text[text.index("[Code]") :]
    code = re.sub(r"\{[^}]*\}", "", code)
    return re.findall(r"'((?:[^'\n]|'')*)'", code)


def problems(english, translated):
    """Return what differs between two catalogs beyond the words themselves."""
    found = []
    if list(translated) != list(english):
        missing = [key for key in english if key not in translated]
        extra = [key for key in translated if key not in english]
        found.append(f"entries differ: missing {missing}, extra {extra}, or another order")
        return found
    for key, source in english.items():
        text = translated[key]
        if re.findall(r"%\d", source) != re.findall(r"%\d", text):
            found.append(f"{key}: values differ")
        if numbers(source) != numbers(text):
            found.append(f"{key}: numbers differ, {numbers(source)} and {numbers(text)}")
        for term in TERMS:
            if term in source and term not in text:
                found.append(f"{key}: lost {term}")
        if stop(source) != stop(text):
            found.append(f"{key}: closing punctuation differs")
        if "%n" in text or "{" in text or "}" in text or "&" in text:
            found.append(f"{key}: holds a character Setup reads as markup")
    for key in ONE_LINE:
        if columns(translated[key]) > ONE_LINE_COLUMNS:
            found.append(f"{key}: longer than one wizard line")
    return found


class InstallerLanguageTests(unittest.TestCase):
    def test_script_and_files_name_the_same_languages(self):
        listed = script_languages(script_text())
        codes = [code for code, _ in listed]
        self.assertEqual(codes, sorted(set(codes), key=codes.index), "a language is listed twice")
        self.assertEqual(codes[0], "en", "Setup falls back to the first language")
        self.assertEqual(sorted(codes), sorted(catalogs()))
        for code, files in listed:
            with self.subTest(language=code):
                self.assertEqual(len(files), 2, files)
                # Wizard texts come only from the pinned compiler, never from a download.
                self.assertTrue(files[0].startswith("compiler:"), files[0])
                self.assertEqual(files[1], f"languages\\{code}.isl")
        self.assertIn("\nShowLanguageDialog=auto\n", script_text())

    def test_languages_follow_the_desktop_monitor(self):
        source = (ROOT / "tools/desktop-gui/i18n.py").read_text(encoding="utf-8")
        monitor = re.findall(r'"([^"]+)"', re.search(r"^LANGUAGES = \(([^)]*)\)", source, re.M).group(1))
        self.assertTrue(WITHOUT_WIZARD_TEXTS <= set(monitor))
        expected = [code for code in monitor if code not in WITHOUT_WIZARD_TEXTS]
        self.assertEqual([code for code, _ in script_languages(script_text())], expected)

    def test_script_reads_exactly_the_defined_entries(self):
        english = catalogs()["en"]
        used = used_entries(script_text())
        self.assertEqual(sorted(set(used) - set(english)), [], "the script reads entries no file defines")
        self.assertEqual(sorted(set(english) - set(used)), [], "entries the script never reads")

    def test_every_language_matches_the_english_entries(self):
        every = catalogs()
        english = every["en"]
        self.assertEqual(problems(english, english), [])
        for code, translated in every.items():
            with self.subTest(language=code):
                self.assertEqual(problems(english, translated), [])
                if code != "en":
                    same = [key for key in english if translated[key] == english[key]]
                    self.assertEqual(same, [], "left in English")

    def test_documented_english_texts_are_unchanged(self):
        english = catalogs()["en"]
        guide = (ROOT / "docs/WINDOWS.md").read_text(encoding="utf-8")
        self.assertIn(f"**{english['ServiceRegister']}**", guide)
        wizard_test = (ROOT / "tests/test_windows_installer.py").read_text(encoding="utf-8")
        self.assertIn(f"entry[1] == '{english['ServicePageCaption']}'", wizard_test)
        self.assertIn(f"startswith('{english['OptionBootstrap'].rstrip(':')}')", wizard_test)

    def test_no_text_for_a_person_is_left_in_the_script(self):
        text = script_text()
        for name in ("Types", "Components", "Tasks", "Run"):
            for line in section(text, name):
                for description in re.findall(r'Description: "([^"]*)"', line):
                    self.assertRegex(description, r"^\{cm:\w+\}$", line)
        prose = [literal for literal in code_literals(text) if re.search(r"[A-Za-z]{3,} [A-Za-z]{2,}", literal)]
        self.assertEqual(sorted(set(prose) - NOT_SHOWN), [])
        self.assertEqual(sorted(NOT_SHOWN - set(prose)), [], "NOT_SHOWN lists a literal the script no longer has")

    def test_shortcut_names_stay_in_english(self):
        text = script_text()
        names = re.findall(r'^Name: "\{group\}\\([^"]+)"', text, re.M)
        self.assertEqual(set(names), SHORTCUTS)
        removed = re.findall(r'Name: "\{group\}\\([^"]+)\.lnk"', "\n".join(section(text, "InstallDelete")))
        self.assertTrue(set(removed) <= SHORTCUTS, removed)

    def test_checker_reports_each_kind_of_difference(self):
        english = catalogs()["en"]

        def changed(key, text):
            return problems(english, {**english, key: text})

        self.assertTrue(changed("SwitchValue", "Use 0 or 1 for the switch."))
        self.assertTrue(changed("MetricsPageText", english["MetricsPageText"].replace("127.0.0.1", "127.0.0.2")))
        self.assertTrue(changed("PowerShellNotStarted", "The shell could not be started."))
        self.assertTrue(changed("OptionPort", "DNS port"))
        self.assertTrue(changed("OptionStartNow", "Start the &service after installation"))
        self.assertTrue(changed("OptionIPv6", "Also listen on IPv6 loopback (::1) " + "and more " * 8))
        self.assertTrue(problems(english, {key: text for key, text in english.items() if key != "TypeFull"}))
        self.assertTrue(problems(english, {**english, "Extra": "text"}))


if __name__ == "__main__":
    unittest.main()
