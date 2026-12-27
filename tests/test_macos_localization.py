"""Check the native Mac app's translations from its Swift sources, without a Mac.

The app compiles its translations in: tools/native-macos/Strings.<language>.swift
holds blocks of two lines, the English text and its translation. English text is
the key. This test reads the sources as text and checks that

- the app, its Info.plist and the catalog files name the same languages,
- every catalog has exactly the keys the app uses, with the same placeholders,
  numbers, technical terms and closing punctuation,
- no text reaches a view without going through `tr`, and
- every English line the model keeps for the log is listed for translation.

It cannot judge the quality of a translation. That needs a reader of the language.
"""
from pathlib import Path
import plistlib
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'tools/native-macos'
LITERAL = r'"((?:[^"\\\n]|\\.)*)"'
VARIABLES = {'fr': 'french', 'de': 'german', 'it': 'italian', 'es': 'spanish', 'zh-Hans': 'chinese',
             'tr': 'turkish', 'ru': 'russian', 'ja': 'japanese', 'el': 'greek'}
VIEWS = ('Views.swift', 'AdvancedView.swift', 'MonitoringViews.swift', 'ProcessInspector.swift',
         'Background.swift', 'App.swift')

# Names that stay as written in every language. A translation must keep each one its English text has.
TERMS = ['::1', '⌘R', '⌘K', 'HTTP/1', 'HTTP/2', 'HTTP/3', 'HTTPS', 'DNS', 'TCP', 'UDP', 'EDNS', 'ECS', 'IPv4',
         'IPv6', 'CIDR', 'PEM', 'CA', 'PID', 'JSON', 'libcurl', 'macOS', 'DNSProxy', 'Mac', 'p50', 'p95', 'p99',
         'URL', 'IP', 'TLS', '(ms)', '(s)', '›', '·', '%']
# Unit symbols that a language writes in its own script or with its own abbreviation.
UNITS = {
    'ru': {'(ms)': '(мс)', '(s)': '(с)'},
    'zh-Hans': {'(ms)': '（毫秒）', '(s)': '（秒）'},
    'ja': {'(s)': '（秒）'},
    'tr': {'(s)': '(sn)'},
}
STOPS = '.。'


def read(name):
    text = (SOURCES / name).read_text(encoding='utf-8')
    assert '\r' not in text, name
    return text


def sources():
    return sorted(path.name for path in SOURCES.glob('*.swift') if not path.name.startswith('Strings.'))


def languages():
    match = re.search(r'static let languages = \[(.*?)\]', read('Localization.swift'))
    return re.findall(LITERAL, match.group(1))


def key_lists():
    """The lists in LocalizationKeys.swift, by name."""
    text = read('LocalizationKeys.swift')
    lists = {}
    for match in re.finditer(r'static let (\w+)(?:: Set<String>)? = \[', text):
        # Scan to the closing bracket. A bracket inside a string literal does not close the list.
        body = re.match(r'(?:[^"\]]|' + LITERAL + r')*', text[match.end():]).group(0)
        lists[match.group(1)] = re.findall(LITERAL, body)
    return lists


def display_keys():
    lists = key_lists()
    names = re.findall(r'\b(\w+Keys)\b', re.search(r'static let displayKeys: \[String\] = (.*?)\n\n',
                                                    read('LocalizationKeys.swift'), re.S).group(1))
    return [key for name in names for key in lists[name]]


def used_keys():
    """Every key the app can look up: literals passed to `tr` and the model text shown in the window."""
    keys = {}
    for name in sources():
        for match in re.finditer(r'\btr\(\s*' + LITERAL, read(name)):
            keys.setdefault(match.group(1), name)
    for key in display_keys():
        keys.setdefault(key, 'LocalizationKeys.swift')
    return keys


def catalog_blocks(language):
    text = read(f'Strings.{language}.swift')
    match = re.fullmatch(r'(?://[^\n]*\n)+extension L10n \{\n    static let (\w+) = #"""\n(.*)\n"""#\n\}\n', text, re.S)
    assert match, f'Strings.{language}.swift must be comments, then one raw string in an L10n extension'
    assert match.group(1) == VARIABLES[language], language
    return match.group(2).split('\n\n')


def catalog(language):
    """Read a catalog the way L10n.parse does: blocks of two lines separated by a blank line."""
    table = {}
    for block in catalog_blocks(language):
        lines = [line for line in block.split('\n') if line]
        if len(lines) == 2:
            table[lines[0]] = lines[1]
    return table


def without_interpolation(text):
    """Drop Swift `\\( … )` interpolations, which may nest parentheses."""
    out, index = [], 0
    while index < len(text):
        if text.startswith('\\(', index):
            depth, index = 1, index + 2
            while index < len(text) and depth:
                depth += {'(': 1, ')': -1}.get(text[index], 0)
                index += 1
        else:
            out.append(text[index])
            index += 1
    return ''.join(out)


def problems(key, text, language):
    """What a translation lost or changed that must stay as in the English text."""
    found = []
    if not text or text != text.strip():
        found.append('empty or padded')
        return found
    if sorted(re.findall(r'\{\d+\}', key)) != sorted(re.findall(r'\{\d+\}', text)):
        found.append('placeholders differ')
    for number in re.findall(r'\d+(?:\.\d+)*', re.sub(r'\{\d+\}', '', key)):
        if number not in text:
            found.append(f'number {number} missing')
    for term in TERMS:
        wanted = UNITS.get(language, {}).get(term, term)
        if re.search(r'(?<![A-Za-z])' + re.escape(term) + r'(?![a-z])', key) and wanted not in text:
            found.append(f'{wanted} missing')
    if key.endswith('…') != text.endswith('…'):
        found.append('ellipsis differs')
    if (key[-1] in STOPS) != (text[-1] in STOPS):
        found.append('final stop differs')
    if key.count('·') != text.count('·') or key.count('›') != text.count('›'):
        found.append('separators differ')
    return found


class Languages(unittest.TestCase):
    def test_app_bundle_and_catalog_files_name_the_same_languages(self):
        listed = languages()
        self.assertEqual(listed[0], 'en')
        self.assertEqual(len(listed), len(set(listed)))
        self.assertEqual(listed[1:], list(VARIABLES), 'this test must know each language')
        info = plistlib.loads((ROOT / 'packaging/macos/Desktop-Info.plist').read_bytes())
        self.assertEqual(info['CFBundleLocalizations'], listed)
        self.assertEqual(info['CFBundleDevelopmentRegion'], 'en')
        files = sorted(path.name for path in SOURCES.glob('Strings.*.swift'))
        self.assertEqual(files, sorted(f'Strings.{language}.swift' for language in listed[1:]))
        table = re.search(r'catalogs: \[String: \[String: String\]\] = \[(.*?)\n    \]', read('Localization.swift'), re.S)
        self.assertEqual(dict(re.findall(r'"([^"]+)": parse\((\w+)\)', table.group(1))), VARIABLES)

    def test_translations_are_compiled_in_not_loaded_from_resources(self):
        # The build copies no .lproj folders, so a system lookup would silently show English.
        for name in sources():
            text = read(name)
            for bypass in ('NSLocalizedString', 'String(localized:', 'LocalizedStringKey', 'LocalizedStringResource'):
                self.assertNotIn(bypass, text, name)
        self.assertEqual(list(ROOT.glob('packaging/macos/**/*.lproj')), [])


class Catalogs(unittest.TestCase):
    def test_keys_are_plain_single_lines(self):
        keys = used_keys()
        self.assertGreater(len(keys), 300)
        for key, name in keys.items():
            with self.subTest(key=key, source=name):
                self.assertEqual(key, key.strip())
                self.assertNotIn('\\', key, 'a key must not need Swift escapes: the catalogs are raw strings')
                self.assertNotIn('"""#', key)
                indexes = sorted(int(index) for index in set(re.findall(r'\{(\d+)\}', key)))
                self.assertEqual(indexes, list(range(len(indexes))), 'placeholders count up from {0}')

    def test_every_catalog_has_exactly_the_keys_the_app_uses(self):
        keys = used_keys()
        for language in languages()[1:]:
            with self.subTest(language=language):
                blocks = catalog_blocks(language)
                for block in blocks:
                    self.assertEqual(len(block.split('\n')), 2, f'not a two-line block: {block[:60]!r}')
                table = catalog(language)
                self.assertEqual(len(table), len(blocks), 'a key appears twice')
                self.assertEqual(sorted(set(keys) - set(table)), [], 'used by the app, not translated')
                self.assertEqual(sorted(set(table) - set(keys)), [], 'translated, no longer used by the app')

    def test_translations_keep_placeholders_numbers_terms_and_punctuation(self):
        for language in languages()[1:]:
            for key, text in catalog(language).items():
                with self.subTest(language=language, key=key):
                    self.assertEqual(problems(key, text, language), [], text)

    def test_the_checks_notice_a_damaged_translation(self):
        key = 'DNS on {0} · port {1}. System DNS unchanged.'
        good = 'DNS sur {0} · port {1}. DNS du système inchangé.'
        self.assertEqual(problems(key, good, 'fr'), [])
        for damaged, reason in ((good.replace('{1}', '{0}'), 'placeholders differ'),
                                (good.replace('DNS', 'SND'), 'DNS missing'),
                                (good.replace(' · ', ', '), 'separators differ'),
                                (good[:-1], 'final stop differs'),
                                (good + ' ', 'empty or padded'), ('', 'empty or padded')):
            self.assertIn(reason, problems(key, damaged, 'fr'), damaged)
        self.assertIn('number 1024 missing', problems('Use a DNS port from 1024 to 65535.', 'Port 65535.', 'de'))
        self.assertIn('ellipsis differs', problems('Choose…', 'Choisir', 'fr'))
        self.assertEqual(problems('Latency (ms)', 'Задержка (мс)', 'ru'), [])
        self.assertIn('(ms) missing', problems('Latency (ms)', 'Latenz', 'de'))


class Sources(unittest.TestCase):
    def test_no_text_reaches_a_view_untranslated(self):
        view = (r'\b(?:Text|Button|Toggle|Label|Section|Picker|LabeledContent|DisclosureGroup|Stepper|TextField|'
                r'SecureField|Menu|Link|GroupBox|Tab|ProgressView|Gauge|ContentUnavailableView|CommandMenu)\(\s*')
        modifier = (r'\.(?:help|accessibilityLabel|accessibilityValue|accessibilityHint|alert|navigationTitle|'
                    r'confirmationDialog|badge)\(\s*')
        argument = r'\b(?:title|prompt|hint|label|message|unit|value|text):\s*'
        for name in VIEWS:
            for number, line in enumerate(read(name).splitlines(), 1):
                for pattern in (view, modifier, argument):
                    for match in re.finditer(pattern + LITERAL, line):
                        shown = without_interpolation(match.group(1))
                        with self.subTest(source=f'{name}:{number}', text=match.group(1)):
                            self.assertIsNone(re.search(r'[^\W\d_]{2,}', shown), 'wrap this text in tr("…")')

    def test_the_check_above_notices_plain_text_and_accepts_values(self):
        self.assertEqual(without_interpolation(r'\(values[index].formatted(.number.precision(.fractionLength(0...2)))) \(unit)'), ' ')
        self.assertIsNone(re.search(r'[^\W\d_]{2,}', without_interpolation(r'\(low)–\(high)')))
        self.assertIsNotNone(re.search(r'[^\W\d_]{2,}', without_interpolation(r'DNS port \(port)')))

    def test_status_lines_the_monitor_sets_are_listed(self):
        lists = key_lists()
        listed = set(lists['statusKeys']) | set(lists['detailKeys'])
        found = set()
        for line in read('Monitor.swift').splitlines():
            if 'func ' in line or not re.search(r'\b(?:clear|describe)\(|\b(?:status|detail|detailKey) = ', line):
                continue
            # Text passed through `tr` was translated where it was made, such as a validation message.
            found.update(re.findall(LITERAL, re.sub(r'\btr\(\s*' + LITERAL, 'tr(', line)))
        self.assertGreater(len(found), 25)
        self.assertEqual(sorted(found - listed), [])
        self.assertEqual(sorted(listed - found), [], 'listed but never set')

    def test_counters_limits_pages_and_service_states_are_listed(self):
        lists = key_lists()
        shown = set(display_keys()) | set(lists['untranslated'])
        counters = re.findall(r'Metric\(label: ' + LITERAL, read('MonitorModel.swift'))
        self.assertEqual(counters, lists['counterKeys'])
        limits = re.findall(r'Limit\(\\\.\w+, "[^"]+", ' + LITERAL, read('AdvancedSettings.swift'))
        self.assertEqual(limits, lists['limitKeys'])
        pages = [text for group in re.findall(r'ForEach\(\[([^\]]*)\], id: \\\.self\)', read('Views.swift'))
                 for text in re.findall(LITERAL, group)]
        self.assertGreaterEqual(len(pages), 9)
        self.assertEqual(sorted(set(pages) - shown), [])
        inspector = read('ProcessInspector.swift')
        states = re.findall(r'state = ' + LITERAL, inspector) + re.findall(r'private var service = ' + LITERAL, inspector)
        states += re.findall(LITERAL, re.search(r'\n[^\n]*"Not loaded"[^\n]*\n', inspector).group(0))
        self.assertGreaterEqual(len(set(states)), 7)
        self.assertEqual(sorted(set(states) - shown), [])

    def test_telemetry_titles_and_labels_are_listed(self):
        lists = key_lists()
        shown = set(display_keys()) | set(lists['untranslated'])
        text = read('Telemetry.swift')
        labels = re.findall(r'sections\.append\(\(' + LITERAL, text)
        self.assertEqual(len(labels), 9)
        for label in re.findall(r'\b(?:row|count|share|capacity)\(\s*' + LITERAL, text):
            labels += [label.replace('\\(label)', role) for role in ('Primary', 'Backup')] if '\\(label)' in label else [label]
        for line in text.splitlines():
            if 'row("Interval"' in line or 'let label = phase' in line:
                labels += re.findall(LITERAL, line)
        self.assertIn('for role in ["primary", "backup"]', text)
        self.assertIn('for (name, group) in [("Client", ["udp", "tcp"]), ("Upstream", ["upstream"])]', text)
        self.assertIn('for p in [50, 95, 99]', text)
        labels += [f'{name} p{p}' for name in ('Client', 'Upstream') for p in (50, 95, 99)]
        labels += re.findall(LITERAL, re.search(r'static let codes = \[(.*?)\]', text).group(1))
        labels = [label for label in labels if label not in ('tls', 'queue')]
        self.assertGreater(len(set(labels)), 80)
        self.assertEqual(sorted(set(labels) - shown), [])
        self.assertEqual(sorted(set(lists['telemetryKeys']) - set(labels)), [], 'listed but never produced')


if __name__ == '__main__':
    unittest.main()
