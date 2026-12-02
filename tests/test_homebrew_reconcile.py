"""Tests for the release automation of the Homebrew pin, with a local `origin`."""

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import unittest.mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "homebrew_pin", ROOT / "scripts/homebrew-pin.py"
)
pin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pin)

FORMULA = ROOT / "Formula/dnsp-modern.rb"
BOT = "github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>"


def git(*args, cwd):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


class Reconcile(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.origin = root / "origin.git"
        git(
            "init",
            "--quiet",
            "--bare",
            "--initial-branch=master",
            str(self.origin),
            cwd=root,
        )
        self.seed = root / "seed"
        self.seed.mkdir()
        git("init", "--quiet", "--initial-branch=master", cwd=self.seed)
        git("remote", "add", "origin", str(self.origin), cwd=self.seed)
        first = self.commit("VERSION", "9.1.0\n", "Release 9.1.0")
        git("tag", "v9.1.0-modern", cwd=self.seed)
        (self.seed / "Formula").mkdir()
        pinned = pin.pin_text(FORMULA.read_text(), "v9.1.0-modern", first)
        self.commit("Formula/dnsp-modern.rb", pinned, "Add the formula")
        self.release = self.commit("VERSION", "9.2.0\n", "Release 9.2.0")
        git("tag", "v9.2.0-modern", cwd=self.seed)
        git("push", "--quiet", "origin", "master", "--tags", cwd=self.seed)
        self.work = root / "work"
        git("clone", "--quiet", str(self.origin), str(self.work), cwd=root)
        self.tags = ["v9.1.0-modern", "v9.2.0-modern", "v9.9.0-beta", "latest"]

    def commit(self, name, content, message):
        (self.seed / name).write_text(content)
        git("add", name, cwd=self.seed)
        git("commit", "--quiet", "-m", message, cwd=self.seed)
        return git("rev-parse", "HEAD", cwd=self.seed)

    def reconcile(self, tags=None, verify=lambda tag: None, **options):
        return pin.reconcile(
            self.work, tags or self.tags, verify, str(self.origin), **options
        )

    def remote(self, ref):
        return git("rev-parse", ref, cwd=self.origin)

    def automation_branches(self):
        return git("ls-remote", "--heads", "origin", "automation/*", cwd=self.work)

    def test_the_newest_release_is_pinned_on_a_branch_and_master_is_untouched(self):
        master = self.remote("refs/heads/master")
        result = self.reconcile()
        branch = "automation/homebrew-v9.2.0-modern"
        candidate = self.remote(f"refs/heads/{branch}")
        self.assertEqual(
            result,
            {
                "changed": True,
                "tag": "v9.2.0-modern",
                "commit": self.release,
                "branch": branch,
                "candidate": candidate,
            },
        )
        self.assertEqual(self.remote("refs/heads/master"), master)
        self.assertEqual(
            git("show", "-s", "--format=%P", candidate, cwd=self.origin), master
        )
        self.assertEqual(
            git("diff", "--name-only", master, candidate, cwd=self.origin),
            "Formula/dnsp-modern.rb",
        )
        text = (
            git("show", f"{candidate}:Formula/dnsp-modern.rb", cwd=self.origin) + "\n"
        )
        self.assertEqual(pin.pinned(text)[1:], ("v9.2.0-modern", self.release))
        self.assertEqual(
            git("show", "-s", "--format=%an <%ae>|%s", candidate, cwd=self.origin),
            f"{BOT}|Pin Homebrew dnsp-modern to v9.2.0-modern",
        )

    def test_running_it_again_gives_the_same_commit(self):
        first = self.reconcile()
        self.assertEqual(self.reconcile(), first)
        self.assertEqual(
            self.remote("refs/heads/" + first["branch"]), first["candidate"]
        )

    def test_a_merged_pin_needs_nothing_and_its_branch_is_removed(self):
        result = self.reconcile()
        git(
            "push",
            "--quiet",
            "origin",
            f"{result['candidate']}:refs/heads/master",
            cwd=self.work,
        )
        self.assertEqual(
            self.reconcile(),
            {"changed": False, "tag": "v9.2.0-modern", "commit": self.release},
        )
        self.assertEqual(self.automation_branches(), "")

    def test_a_branch_made_on_an_older_master_is_replaced(self):
        old = self.reconcile()
        later = self.commit("NOTES", "x\n", "Later work")
        git("push", "--quiet", "origin", "master", cwd=self.seed)
        new = self.reconcile()
        self.assertNotEqual(new["candidate"], old["candidate"])
        self.assertEqual(
            git("show", "-s", "--format=%P", new["candidate"], cwd=self.origin), later
        )
        self.assertEqual(self.remote("refs/heads/" + new["branch"]), new["candidate"])

    def test_nothing_is_pushed_for_a_release_that_is_not_complete(self):
        def incomplete(tag):
            raise pin.PinError(f"{tag} still has assets that are not fully uploaded")

        with self.assertRaisesRegex(pin.PinError, "not fully uploaded"):
            self.reconcile(verify=incomplete)
        self.assertEqual(self.automation_branches(), "")

    def test_a_release_outside_the_default_branch_is_refused(self):
        git("checkout", "--quiet", "--orphan", "other", cwd=self.seed)
        self.commit("VERSION", "9.3.0\n", "Unrelated release")
        git("tag", "v9.3.0-modern", cwd=self.seed)
        git("push", "--quiet", "origin", "v9.3.0-modern", cwd=self.seed)
        with self.assertRaisesRegex(pin.PinError, "is not part of master"):
            self.reconcile(tags=[*self.tags, "v9.3.0-modern"])
        self.assertEqual(self.automation_branches(), "")

    def test_the_newest_stable_tag_is_chosen_by_number(self):
        names = [
            "v4.9.0-modern",
            "v9.2.0-modern",
            "v4.12.4-modern",
            "v5.0.0-beta",
            "v4.99",
        ]
        self.assertEqual(pin.newest_stable(names), "v9.2.0-modern")
        with self.assertRaisesRegex(pin.PinError, "No published stable release"):
            pin.newest_stable(["v5.0.0-beta", "latest"])

    def test_only_a_public_release_with_all_assets_uploaded_counts(self):
        sums = {"name": "SHA256SUMS", "state": "uploaded", "size": 10}
        package = {
            "name": "dnsp-modern-9.2.0-macos-arm64.tar.gz",
            "state": "uploaded",
            "size": 99,
        }
        good = {
            "tag_name": "v9.2.0-modern",
            "draft": False,
            "prerelease": False,
            "published_at": "2026-12-02T10:00:00Z",
            "assets": [sums, package],
        }
        pin.check_release(good, "v9.2.0-modern")
        broken = {
            "draft": {"draft": True},
            "prerelease": {"prerelease": True},
            "unpublished": {"published_at": None},
            "another tag": {"tag_name": "v9.1.0-modern"},
            "no manifest": {"assets": [package]},
            "partial upload": {"assets": [sums, {**package, "state": "starter"}]},
            "empty asset": {"assets": [sums, {**package, "size": 0}]},
            "duplicate": {"assets": [sums, package, sums]},
        }
        for name, change in broken.items():
            with self.subTest(name), self.assertRaises(pin.PinError):
                pin.check_release({**good, **change}, "v9.2.0-modern")

    def test_command_line_writes_outputs_and_a_pull_request_link(self):
        root = Path(self.temp.name)
        tags, outputs, summary = root / "tags.txt", root / "output", root / "summary"
        tags.write_text("\n".join(self.tags))
        environment = {
            "GITHUB_OUTPUT": str(outputs),
            "GITHUB_STEP_SUMMARY": str(summary),
        }
        previous = Path.cwd()
        try:
            os.chdir(self.work)
            with unittest.mock.patch.dict(os.environ, environment):
                with contextlib.redirect_stdout(io.StringIO()):
                    status = pin.main(
                        [
                            "--remote",
                            str(self.origin),
                            "reconcile",
                            "--tags-file",
                            str(tags),
                        ]
                    )
        finally:
            os.chdir(previous)
        self.assertEqual(status, 0)
        values = dict(line.split("=", 1) for line in outputs.read_text().splitlines())
        self.assertEqual(values["changed"], "true")
        self.assertEqual(values["branch"], "automation/homebrew-v9.2.0-modern")
        self.assertIn(
            "https://github.com/fantuz/DNSProxy/compare/master"
            "...automation/homebrew-v9.2.0-modern?expand=1",
            summary.read_text(),
        )


if __name__ == "__main__":
    unittest.main()
