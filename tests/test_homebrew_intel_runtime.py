"""Check the frozen Intel Homebrew desktop runtime and where the workflows use it."""
import importlib.util
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("intel_runtime", ROOT / "scripts/homebrew-intel-runtime.py")
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)

MACOS = (ROOT / ".github/workflows/dnsp-modern-macos.yml").read_text(encoding="utf-8")
HOMEBREW = (ROOT / ".github/workflows/dnsp-modern-homebrew.yml").read_text(encoding="utf-8")
PLAN = (ROOT / ".github/workflows/dnsp-modern.yml").read_text(encoding="utf-8")


def tapped(name, version=None, sha256=None):
    wanted_version, wanted_sha = runtime.FORMULAE[name]
    return {"name": name, "versions": {"stable": version or wanted_version},
            "bottle": {"stable": {"files": {"sonoma": {"sha256": sha256 or wanted_sha}}}}}


class FakeBrew:
    """Record each command and answer it the way Homebrew and git would."""

    def __init__(self, *, failures=0, head=None, versions=None, poured=True, offered=None):
        self.calls = []
        self.failures = failures
        self.head = head or runtime.CORE_SHA
        self.versions = versions or {name: version for name, (version, _) in runtime.FORMULAE.items()}
        self.poured = poured
        self.offered = offered or {}

    def __call__(self, argv):
        self.calls.append(list(argv))
        if argv[:3] == ["brew", "tap", "--force"] and self.failures:
            self.failures -= 1
            raise subprocess.CalledProcessError(1, argv)
        if argv[:2] == ["brew", "--repository"]:
            return "/usr/local/Homebrew/Library/Taps/homebrew/homebrew-core\n"
        if argv[:2] == ["git", "-C"] and argv[3] == "rev-parse":
            return self.head + "\n"
        if argv[:3] == ["brew", "info", "--json=v2"] and argv[3] != "--formula":
            name = argv[3].rsplit("/", 1)[1]
            return json.dumps({"formulae": [self.offered.get(name) or tapped(name)]})
        if argv[:4] == ["brew", "info", "--json=v2", "--formula"]:
            keg = [{"poured_from_bottle": self.poured}]
            return json.dumps({"formulae": [{"name": name, "installed": keg} for name in argv[4:]]})
        if argv[:3] == ["brew", "list", "--versions"] and len(argv) == 4:
            return f"{argv[3]} {self.versions[argv[3]]}\n"
        if argv[:3] == ["brew", "list", "--versions"]:
            return "gtk4 4.22.4\npygobject3 3.56.3\n"
        return ""

    def commands(self):
        return [" ".join(call[:5]) for call in self.calls]


class ConstantsTests(unittest.TestCase):
    def test_pin_is_a_full_commit_and_checksums_are_sha256(self):
        self.assertRegex(runtime.CORE_SHA, r"^[0-9a-f]{40}$")
        for name, (version, sha256) in runtime.FORMULAE.items():
            self.assertRegex(version, r"^\d+\.\d+\.\d+$", name)
            self.assertRegex(sha256, r"^[0-9a-f]{64}$", name)
        self.assertEqual({"gtk4", "pygobject3"}, set(runtime.FORMULAE))


class RetryTests(unittest.TestCase):
    def test_transient_tap_failures_back_off_five_then_ten_seconds(self):
        brew, delays = FakeBrew(failures=2), []
        runtime.install(brew, sleep=delays.append)
        self.assertEqual([5, 10], delays)
        self.assertEqual(3, sum(call[:3] == ["brew", "tap", "--force"] for call in brew.calls))

    def test_three_failed_attempts_stop_the_install(self):
        brew, delays = FakeBrew(failures=3), []
        with self.assertRaises(subprocess.CalledProcessError):
            runtime.install(brew, sleep=delays.append)
        self.assertEqual([5, 10], delays)
        self.assertFalse(any(call[:2] == ["brew", "install"] for call in brew.calls))


class InstallTests(unittest.TestCase):
    def test_commands_run_in_the_pinned_order_with_forced_bottles(self):
        brew = FakeBrew()
        runtime.install(brew, sleep=lambda _: None)
        order = [call[:2] if call[0] == "brew" else call[3] for call in brew.calls]
        self.assertLess(order.index("fetch"), order.index("checkout"))
        self.assertLess(order.index("checkout"), order.index("rev-parse"))
        self.assertLess(order.index("rev-parse"), order.index(["brew", "info"]))
        self.assertLess(order.index(["brew", "info"]), order.index(["brew", "install"]))
        install = next(call for call in brew.calls if call[:2] == ["brew", "install"])
        self.assertEqual(["brew", "install", "--formula", "--force-bottle",
                          "homebrew/core/gtk4", "homebrew/core/pygobject3"], install)
        fetch = next(call for call in brew.calls if "fetch" in call)
        self.assertEqual(["--no-tags", "--depth=1", "origin", runtime.CORE_SHA], fetch[4:])

    def test_a_tap_that_does_not_land_on_the_pin_is_rejected(self):
        brew = FakeBrew(head="0" * 40)
        with self.assertRaisesRegex(runtime.RuntimeMismatch, "not the pinned"):
            runtime.install(brew, sleep=lambda _: None)
        self.assertFalse(any(call[:2] == ["brew", "install"] for call in brew.calls))

    def test_unexpected_version_or_bottle_is_rejected_before_installing(self):
        for offered in ({"gtk4": tapped("gtk4", version="4.23.0")},
                        {"pygobject3": tapped("pygobject3", sha256="f" * 64)}):
            brew = FakeBrew(offered=offered)
            with self.assertRaises(runtime.RuntimeMismatch):
                runtime.install(brew, sleep=lambda _: None)
            self.assertFalse(any(call[:2] == ["brew", "install"] for call in brew.calls))

    def test_a_missing_sonoma_bottle_is_rejected(self):
        formula = tapped("gtk4")
        formula["bottle"]["stable"]["files"] = {"arm64_sonoma": {"sha256": "a" * 64}}
        with self.assertRaisesRegex(runtime.RuntimeMismatch, "gtk4 sonoma bottle"):
            runtime.install(FakeBrew(offered={"gtk4": formula}), sleep=lambda _: None)

    def test_a_source_build_is_not_accepted_as_a_bottle_install(self):
        with self.assertRaisesRegex(runtime.RuntimeMismatch, "not poured from a bottle"):
            runtime.install(FakeBrew(poured=False), sleep=lambda _: None)

    def test_installed_version_must_match_exactly(self):
        brew = FakeBrew(versions={"gtk4": "4.22.5", "pygobject3": "3.56.3"})
        with self.assertRaisesRegex(runtime.RuntimeMismatch, "expected 'gtk4 4.22.4'"):
            runtime.install(brew, sleep=lambda _: None)


class CommandLineTests(unittest.TestCase):
    def test_success_records_the_pin_and_exports_the_api_setting(self):
        with tempfile.TemporaryDirectory() as temp:
            record, env_file = Path(temp, "dist/runtime.txt"), Path(temp, "github-env")
            old = os.environ.get("GITHUB_ENV")
            os.environ["GITHUB_ENV"] = str(env_file)
            try:
                status = runtime.main(["install", "--record", str(record), "--github-env"], FakeBrew())
            finally:
                os.environ.pop("GITHUB_ENV", None) if old is None else os.environ.update(GITHUB_ENV=old)
            self.assertEqual(0, status)
            self.assertEqual("HOMEBREW_NO_INSTALL_FROM_API=1\n", env_file.read_text())
            self.assertEqual(f"homebrew-core {runtime.CORE_SHA}\ngtk4 4.22.4\npygobject3 3.56.3\n",
                             record.read_text())

    def test_failure_reports_an_annotation_and_writes_no_record(self):
        with tempfile.TemporaryDirectory() as temp:
            record = Path(temp, "runtime.txt")
            self.assertEqual(1, runtime.main(["install", "--record", str(record)], FakeBrew(poured=False)))
            self.assertFalse(record.exists())

    def test_subprocess_environment_blocks_an_automatic_update(self):
        seen = {}

        def fake_run(argv, **kwargs):
            seen.update(kwargs["env"])
            return subprocess.CompletedProcess(argv, 0, stdout="")

        original = runtime.subprocess.run
        runtime.subprocess.run = fake_run
        try:
            runtime.run_command(["brew", "--version"])
        finally:
            runtime.subprocess.run = original
        self.assertEqual("1", seen["HOMEBREW_NO_AUTO_UPDATE"])
        self.assertEqual("1", seen["HOMEBREW_NO_INSTALL_FROM_API"])


def step(workflow, name):
    """The text of one named workflow step, up to the next step."""
    match = re.search(rf"^      - name: {re.escape(name)}\n(.*?)(?=^      - |\Z)", workflow, re.DOTALL | re.MULTILINE)
    assert match, f"step not found: {name}"
    return match.group(1)


class WorkflowTests(unittest.TestCase):
    def test_native_macos_uses_the_pin_only_on_intel(self):
        intel = step(MACOS, "Install the pinned Intel Homebrew desktop runtime")
        self.assertIn("if: matrix.arch == 'x86_64'", intel)
        self.assertIn("python3 scripts/homebrew-intel-runtime.py install", intel)
        self.assertIn("--record dist/macos-gui-runtime.txt", intel)
        self.assertIn("--github-env", intel)
        current = step(MACOS, "Install optional Homebrew desktop dependencies")
        self.assertIn("if: matrix.arch != 'x86_64'", current)
        self.assertIn("brew install gtk4 pygobject3", current)
        self.assertEqual(1, MACOS.count("brew install gtk4 pygobject3"))

    def test_native_macos_gives_the_intel_leg_room_for_the_pinned_clone(self):
        self.assertIn("timeout-minutes: ${{ matrix.timeout_minutes }}", MACOS)
        matrix = re.search(r"include:\n(.*?)\n    steps:", MACOS, re.DOTALL).group(1)
        self.assertRegex(matrix, r"macos-15-intel\n\s+arch: x86_64\n(?:\s+#.*\n)?\s+timeout_minutes: 45")
        self.assertRegex(matrix, r"macos-26\n\s+arch: arm64\n\s+timeout_minutes: 30")

    def test_native_macos_retries_only_arm64_on_macos_15(self):
        self.assertIn("runs-on: ${{ github.run_attempt == '2' && matrix.retry_runner || matrix.runner }}", MACOS)
        self.assertEqual(1, MACOS.count("retry_runner:"))
        self.assertRegex(MACOS, r"runner: macos-26\n\s+arch: arm64\n\s+timeout_minutes: 30\n\s+retry_runner: macos-15\n")

    def test_homebrew_workflow_uses_the_pin_only_on_intel(self):
        intel = step(HOMEBREW, "Install the pinned Intel desktop runtime")
        self.assertIn("if: matrix.arch == 'x86_64'", intel)
        self.assertIn("python3 scripts/homebrew-intel-runtime.py install --github-env", intel)
        current = step(HOMEBREW, "Install the optional desktop runtime")
        self.assertIn("if: matrix.arch != 'x86_64'", current)
        self.assertIn("brew install gtk4 pygobject3", current)
        self.assertEqual(1, HOMEBREW.count("brew install gtk4 pygobject3"))
        # The formula under test must still be built and tested before the runtime is replaced.
        self.assertLess(HOMEBREW.index("Build and install from source"),
                        HOMEBREW.index("Install the pinned Intel desktop runtime"))

    def test_the_plan_job_runs_these_tests_and_watches_the_script(self):
        self.assertIn("python3 tests/test_homebrew_intel_runtime.py -v", PLAN)
        for check in ("macos", "homebrew"):
            line = re.search(rf"check_paths {check} (.*?)\n(?=\s+check_paths|\n)", PLAN, re.DOTALL).group(1)
            self.assertIn("scripts/homebrew-intel-runtime.py", line, check)


if __name__ == "__main__":
    unittest.main()
