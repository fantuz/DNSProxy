"""Tests for the Homebrew formula pin, using local Git repositories."""

import contextlib
import importlib.util
import io
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "homebrew_pin", ROOT / "scripts/homebrew-pin.py"
)
pin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pin)

FORMULA = ROOT / "Formula/dnsp-modern.rb"


def git(*args, cwd):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class ReleaseRepository(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "remote"
        self.repo.mkdir()
        git("init", "--quiet", "--initial-branch=master", cwd=self.repo)
        self.text = FORMULA.read_text()
        # Keep the fake releases independent of the live formula version.
        self.text = self.formula("v4.12.0-modern", "0" * 40)

    def release(self, tag, version, *, annotated=False):
        (self.repo / "VERSION").write_text(version + "\n")
        git("add", "VERSION", cwd=self.repo)
        git("commit", "--quiet", "-m", f"Release {version}", cwd=self.repo)
        git(*(["tag", "-a", "-m", tag] if annotated else ["tag"]), tag, cwd=self.repo)
        return git("rev-parse", "HEAD", cwd=self.repo)

    def formula(self, tag, commit):
        match, _, _ = pin.pinned(self.text)
        stanza = (
            '  url "https://github.com/fantuz/DNSProxy.git",\n'
            f'      tag:      "{tag}",\n      revision: "{commit}"\n'
        )
        return self.text[: match.start()] + stanza + self.text[match.end() :]

    def test_repinning_moves_tag_and_commit_together_and_nothing_else(self):
        first = self.release("v4.12.0-modern", "4.12.0")
        second = self.release("v4.13.0-modern", "4.13.0")
        text = self.formula("v4.12.0-modern", first)
        updated = pin.pin(text, "v4.13.0-modern", str(self.repo))
        self.assertIn(
            f'tag:      "v4.13.0-modern",\n      revision: "{second}"\n', updated
        )
        self.assertEqual(
            updated.replace("v4.13.0-modern", "v4.12.0-modern").replace(second, first),
            text,
        )
        self.assertEqual(pin.check(updated, str(self.repo)), ("v4.13.0-modern", second))

    def test_an_annotated_tag_pins_the_commit_not_the_tag_object(self):
        commit = self.release("v4.13.0-modern", "4.13.0", annotated=True)
        updated = pin.pin(self.text, "v4.13.0-modern", str(self.repo))
        self.assertIn(f'revision: "{commit}"', updated)
        self.assertEqual(pin.check(updated, str(self.repo)), ("v4.13.0-modern", commit))

    def test_a_tag_that_moved_is_reported(self):
        old = self.release("v4.13.0-modern", "4.13.0")
        text = self.formula("v4.13.0-modern", old)
        (self.repo / "other").write_text("x")
        git("add", "other", cwd=self.repo)
        git("commit", "--quiet", "-m", "later", cwd=self.repo)
        git("tag", "-f", "v4.13.0-modern", cwd=self.repo)
        with self.assertRaisesRegex(pin.PinError, "now names"):
            pin.check(text, str(self.repo))

    def test_a_tag_whose_source_has_another_version_is_refused(self):
        self.release("v4.13.0-modern", "4.12.9")
        with self.assertRaisesRegex(pin.PinError, "VERSION is '4.12.9'"):
            pin.pin(self.text, "v4.13.0-modern", str(self.repo))

    def test_an_older_release_never_replaces_a_newer_pin(self):
        commit = self.release("v4.1.0-modern", "4.1.0")
        text = self.formula("v4.13.0-modern", "0" * 40)
        with self.assertRaisesRegex(pin.PinError, "newer than"):
            pin.pin(text, "v4.1.0-modern", str(self.repo))
        self.assertNotIn(commit, text)

    def test_a_missing_tag_and_odd_tag_names_are_errors(self):
        self.release("v4.13.0-modern", "4.13.0")
        with self.assertRaisesRegex(pin.PinError, "git fetch failed"):
            pin.pin(self.text, "v9.9.9-modern", str(self.repo))
        for tag in (
            "4.13.0",
            "v4.13-modern",
            "v4.13.0",
            "v4.13.0-modern.1",
            "../v4.13.0-modern",
        ):
            with (
                self.subTest(tag=tag),
                self.assertRaisesRegex(pin.PinError, "not a release tag"),
            ):
                pin.pin(self.text, tag, str(self.repo))

    def test_a_short_revision_is_refused(self):
        commit = self.release("v4.13.0-modern", "4.13.0")
        with self.assertRaisesRegex(pin.PinError, "full commit hash"):
            pin.check(self.formula("v4.13.0-modern", commit[:12]), str(self.repo))

    def test_command_line_pin_then_check(self):
        commit = self.release("v4.13.0-modern", "4.13.0")
        formula = Path(self.temp.name) / "dnsp-modern.rb"
        formula.write_text(self.text)
        arguments = ["--formula", str(formula), "--remote", str(self.repo)]
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(pin.main([*arguments, "pin", "v4.13.0-modern"]), 0)
            self.assertEqual(pin.main([*arguments, "check", "v4.13.0-modern"]), 0)
        self.assertIn(commit, output.getvalue())
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(pin.main([*arguments, "check", "v4.12.0-modern"]), 1)
        self.assertIn("pins v4.13.0-modern", errors.getvalue())

    def test_local_copy_builds_a_tarball_and_keeps_the_rest_of_the_recipe(self):
        tarball = Path(self.temp.name) / "dnsp-modern-4.13.0.tar.gz"
        tarball.write_bytes(b"source")
        copy = pin.local_copy(self.text, tarball)
        self.assertIn(f'url "{tarball.as_uri()}"\n  sha256 "', copy)
        self.assertNotIn("revision:", copy)
        self.assertNotIn("github.com/fantuz/DNSProxy.git", copy)
        self.assertTrue(copy.startswith(self.text[: self.text.index("  url ")]))
        self.assertTrue(copy.endswith(self.text[self.text.index("\n  license") :]))
        with self.assertRaisesRegex(pin.PinError, "so Homebrew can read its version"):
            pin.local_copy(self.text, Path(self.temp.name) / "source.tar.gz")


class RepositoryFormula(unittest.TestCase):
    def test_the_formula_names_a_release_that_is_not_ahead_of_this_source(self):
        _, tag, commit = pin.pinned(FORMULA.read_text())
        self.assertRegex(commit, r"^[0-9a-f]{40}$")
        current = tuple(int(part) for part in (ROOT / "VERSION").read_text().split("."))
        self.assertLessEqual(pin.version(tag), current)

    def test_the_formula_keeps_the_properties_users_rely_on(self):
        text = FORMULA.read_text()
        self.assertIn("depends_on macos: :sequoia", text)
        self.assertIn('skip_clean "libexec"', text)
        self.assertIn('system "/bin/bash", "scripts/build-macos.sh"', text)
        self.assertNotIn('depends_on "gtk4"', text)  # the monitor stays optional
        self.assertIn("keep_alive crashed: true", text)
        self.assertTrue(text.endswith("end\n"))

    def test_the_service_runs_what_the_console_launcher_runs(self):
        launcher = (ROOT / "packaging/macos/Start-DNSProxy.command").read_text()
        command = launcher.strip().splitlines()[-1].split()
        self.assertEqual(command[:2], ["exec", "./dnsp-modern"])
        service = re.search(
            r'run \[opt_bin/"dnsp-modern", (.*?)\]', FORMULA.read_text(), re.S
        )
        self.assertEqual(re.findall(r'"([^"]+)"', service[1]), command[2:])


if __name__ == "__main__":
    unittest.main()
