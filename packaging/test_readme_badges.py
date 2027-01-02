#!/usr/bin/env python3
"""Checks for the project page (README.md) and the guides it links to.

The page follows the layout shared with the sibling projects: three
call-to-action badges, then one ``What | State`` table of small badges. This
test keeps that shape, ties each fixed-text badge to a file in the repository,
and resolves every relative link and heading anchor in the guides.

Run it with ``python3 -I packaging/test_readme_badges.py``. It needs only the
standard library and reads tracked files; it makes no network request.
"""
import posixpath
import re
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "fantuz/DNSProxy"
README = "README.md"
WEBSITE = "https://fantuz.github.io/DNSProxy/"
BLOCK = re.compile(r"<!-- project-badges:start -->\n(.*?)\n<!-- project-badges:end -->", re.S)
BADGE = re.compile(r'<a href="([^"]+)"><img src="([^"]+)" alt="([^"]*)"((?: height="\d+")?)></a>')
CALL_TO_ACTION = "style=for-the-badge"
LINK = re.compile(r'\]\(([^)\s]+)\)|(?:href|src)="([^"]+)"')
EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)")
VERSION_IN_FILE_NAME = re.compile(r"dnsp-modern(?:-gui)?[_-](\d+\.\d+\.\d+)")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def outside_code(text):
    """The lines of a Markdown file outside fenced code, without inline code.

    A link written between backticks is an example, not a link.
    """
    fence = False
    for line in text.split("\n"):
        if line.startswith("```"):
            fence = not fence
        elif not fence:
            yield line if line.startswith("#") else re.sub(r"`[^`]*`", "", line)


def slug(heading):
    """The anchor GitHub gives a heading."""
    heading = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    heading = re.sub(r"<[^>]+>", "", heading).replace("`", "").replace("*", "")
    heading = unicodedata.normalize("NFC", heading).strip().lower()
    return "".join(c for c in heading if c.isalnum() or c in "-_ ").replace(" ", "-")


def anchors(path):
    seen, found = {}, set()
    for line in outside_code(read(path)):
        match = re.match(r"^#{1,6} (.+)$", line)
        if match:
            name = slug(match.group(1))
            count = seen.get(name, 0)
            seen[name] = count + 1
            found.add(name if count == 0 else f"{name}-{count}")
    return found


def guides():
    """The project page and every guide whose links this test follows."""
    paths = [README, "CONTRIBUTING.md", "SECURITY.md", "packaging/README-packaging.md", "docs/images/README.md"]
    paths += sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "docs").glob("*.md"))
    return paths


class ProjectPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read(README)
        blocks = BLOCK.findall(cls.page)
        assert len(blocks) == 1, "README.md needs exactly one project-badges block"
        cls.block = blocks[0]
        cls.rows = cls.block.split("\n")[2:]
        cls.badges = BADGE.findall(cls.block)

    def test_badge_block_is_one_what_state_table(self):
        lines = self.block.split("\n")
        self.assertEqual(lines[:2], ["| What | State |", "| --- | --- |"])
        labels = []
        for row in self.rows:
            with self.subTest(row=row[:40]):
                match = re.fullmatch(r"\| \*\*([^*|]+)\*\* \| (.+) \|", row)
                self.assertIsNotNone(match, "a row is a bold label and its badges")
                labels.append(match.group(1))
                self.assertEqual(BADGE.sub("", match.group(2)).strip(), "", "badges only")
        self.assertEqual(len(labels), len(set(labels)))
        # The rows every project in the family starts and ends with.
        self.assertEqual(labels[:3], ["Checks", "Release", "Runs on"])
        self.assertEqual(labels[-1], "Activity")

    def test_every_small_badge_has_alt_text_and_the_same_height(self):
        self.assertGreaterEqual(len(self.badges), 20)
        for href, src, alt, height in self.badges:
            with self.subTest(badge=src):
                self.assertTrue(alt.strip(), "alt text")
                self.assertEqual(height, ' height="20"')
                self.assertNotIn(CALL_TO_ACTION, src)

    def test_three_call_to_action_badges_sit_above_the_table(self):
        above, below = self.page.split("<!-- project-badges:start -->")
        self.assertEqual(above.count(CALL_TO_ACTION), 3)
        self.assertNotIn(CALL_TO_ACTION, below)
        for href, src, alt, _ in BADGE.findall(above):
            with self.subTest(badge=src):
                self.assertTrue(alt.strip(), "alt text")
                self.assertTrue(href.startswith(f"https://github.com/{REPO}/releases/latest"))

    def test_workflow_badges_name_workflows_that_exist(self):
        found = 0
        for href, src, _, _ in self.badges:
            match = re.search(r"/actions/workflows/([^/]+)/badge\.svg\?branch=master$", src)
            if match:
                found += 1
                with self.subTest(workflow=match.group(1)):
                    self.assertTrue((ROOT / ".github/workflows" / match.group(1)).is_file())
                    self.assertIn(f"/actions/workflows/{match.group(1)}", href)
        self.assertGreaterEqual(found, 4)

    def test_fixed_text_badges_point_at_their_source(self):
        """A badge whose text is typed in, not fetched, links to what backs it."""
        for href, src, _, _ in self.badges:
            if "img.shields.io/badge/" not in src:
                continue
            with self.subTest(badge=src):
                rfc = re.search(r"RFC(?:_|%20)(\d{4})", src)
                if href.startswith("https://www.rfc-editor.org/rfc/"):
                    self.assertIsNotNone(rfc)
                    self.assertTrue(href.endswith(f"/rfc{rfc.group(1)}"))
                elif href.startswith(f"https://github.com/{REPO}/") or href == WEBSITE:
                    pass
                else:
                    self.assertIsNone(EXTERNAL.match(href), "a file in this repository")
                    target = href.partition("#")[0]
                    self.assertTrue((ROOT / target).exists(), target)
                    if rfc:
                        self.assertIn(f"RFC {rfc.group(1)}", read(target))

    def test_facts_named_on_badges_match_the_repository(self):
        text = self.block
        self.assertIn("badge/core-C11-", text)
        self.assertIn("-std=c11", read("modern.mk"))
        self.assertIn("badge/Dependabot-weekly-", text)
        self.assertIn("interval: weekly", read(".github/dependabot.yml"))
        self.assertIn("badge/macOS_15%2B-", text)
        self.assertIn("<string>15.0</string>", read("packaging/macos/Desktop-Info.plist"))
        languages = re.search(r"badge/languages-(\d+)-", text)
        self.assertIsNotNone(languages)
        gtk = len(list((ROOT / "tools/desktop-gui").glob("strings_*.py")))
        mac = len(list((ROOT / "tools/native-macos").glob("Strings.*.swift")))
        # English is the built-in text; each other language is one module.
        self.assertEqual(int(languages.group(1)), gtk + 1)
        self.assertEqual(int(languages.group(1)), mac + 1)

    def test_download_examples_name_the_current_version(self):
        version = read("VERSION").strip()
        named = VERSION_IN_FILE_NAME.findall(self.page)
        self.assertTrue(named, "the page shows one real file name")
        self.assertEqual(set(named), {version})
        contains = re.findall(r"Release (\d+\.\d+\.\d+) contains", read("docs/INSTALL.md"))
        self.assertEqual(contains, [version])

    def test_every_option_in_the_guide_is_on_the_page(self):
        """The options-by-purpose table names each flag of docs/OPTIONS.md."""
        flags = set()
        for line in read("docs/OPTIONS.md").split("\n"):
            if line.startswith("| `-"):
                flags.update(re.findall(r"`(--?[A-Za-z][\w-]*)", line.split("|")[1]))
        self.assertGreaterEqual(len(flags), 30)
        start = self.page.index("### Options by purpose")
        table = self.page[start:self.page.index("\n\n", self.page.index("| --- |", start))]
        on_page = set(re.findall(r"`(--?[A-Za-z][\w-]*)", table))
        self.assertEqual(flags - on_page, set(), "missing from the page")
        self.assertEqual(on_page - flags, set(), "not in docs/OPTIONS.md")

    def test_security_overview_matches_the_policy(self):
        policy = read("SECURITY.md")
        self.assertIn("## Security and release assurance", policy)
        self.assertIn("(SECURITY.md#security-and-release-assurance)", self.page)
        # Statements both pages make must stay true of the repository.
        self.assertIn("interval: weekly", read(".github/dependabot.yml"))
        workflow = read(".github/workflows/dnsp-modern.yml")
        self.assertIn("environment: apple-signing", workflow)
        self.assertIn("scripts/verify-release-assets.py", workflow)
        self.assertIn("unsigned", read("docs/WINDOWS.md"))
        unpinned = []
        for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
            for line in path.read_text(encoding="utf-8").split("\n"):
                match = re.match(r"\s*(?:- )?uses: (\S+)", line)
                if match and not match.group(1).startswith("./"):
                    if not re.search(r"@[0-9a-f]{40}$", match.group(1)):
                        unpinned.append(f"{path.name}: {match.group(1)}")
        self.assertEqual(unpinned, [], "every action is pinned to a commit")

    def test_images_exist_have_alt_text_and_are_described(self):
        notes = read("docs/images/README.md")
        shown = re.findall(r'<img src="([^"]+)"[^>]*?alt="([^"]*)"', self.page.split("<!-- project-badges:end -->")[1])
        self.assertGreaterEqual(len(shown), 5)
        for src, alt in shown:
            with self.subTest(image=src):
                self.assertTrue((ROOT / src).is_file())
                self.assertGreater(len(alt), 40, "say what the screenshot shows")
                self.assertIn(posixpath.basename(src), notes)


class Guides(unittest.TestCase):
    def test_relative_links_and_anchors_resolve(self):
        checked = 0
        for path in guides():
            here = posixpath.dirname(path)
            for line in outside_code(read(path)):
                for a, b in LINK.findall(line):
                    url = a or b
                    if EXTERNAL.match(url):
                        continue
                    file, _, fragment = url.partition("#")
                    target = posixpath.normpath(posixpath.join(here, file)) if file else path
                    with self.subTest(guide=path, link=url):
                        checked += 1
                        self.assertFalse(target.startswith(".."), "stays inside the repository")
                        self.assertTrue((ROOT / target).exists(), f"{target} does not exist")
                        if fragment and target.endswith(".md"):
                            self.assertIn(fragment, anchors(target), f"no heading #{fragment} in {target}")
        self.assertGreater(checked, 200)

    def test_every_guide_is_in_the_index(self):
        index = read("docs/README.md")
        for path in sorted((ROOT / "docs").glob("*.md")):
            if path.name != "README.md":
                with self.subTest(guide=path.name):
                    self.assertIn(f"]({path.name})", index)

    def test_moved_sections_are_still_reachable(self):
        """Headings other pages and the website link to keep their anchors."""
        expected = {
            "docs/ARCHITECTURE.md": ["architecture-and-protocol-scope", "client-subnet-and-cookies",
                                     "client-access-and-fairness"],
            "docs/CACHE.md": ["optional-in-memory-answer-cache"],
            "docs/METRICS.md": ["metrics-and-observability", "logs-and-prometheus-metrics",
                                "on-demand-status-report"],
            "docs/OPTIONS.md": ["dnsp-modern-options", "optional-upstream-http3", "ipv4-and-ipv6-listeners"],
            "docs/BUILD.md": ["build-test-and-run", "quick-tests"],
            "docs/RELEASES.md": ["packages-and-releases"],
            "docs/INSTALL.md": ["debian-packaging-and-systemd"],
        }
        for path, names in expected.items():
            found = anchors(path)
            for name in names:
                with self.subTest(guide=path, anchor=name):
                    self.assertIn(name, found)


if __name__ == "__main__":
    unittest.main()
