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
    def test_native_release_exercises_the_monitor_without_brew(self):
        self.assertNotIn("brew install", MACOS)
        self.assertNotIn("homebrew-intel-runtime.py install", MACOS)
        self.assertIn("scripts/test-native-macos.sh", MACOS)
        self.assertIn("test_native_window_without_homebrew", MACOS)

    def test_native_macos_time_limits(self):
        self.assertIn("timeout-minutes: ${{ matrix.timeout_minutes }}", MACOS)
        matrix = re.search(r"include:\n(.*?)\n    steps:", MACOS, re.DOTALL).group(1)
        self.assertRegex(matrix, r"macos-15-intel\n\s+arch: x86_64\n(?:\s+#.*\n)?\s+timeout_minutes: 45")
        self.assertRegex(matrix, r"macos-26\n\s+arch: arm64\n\s+timeout_minutes: 30")

    # A re-run alternates between the two Apple Silicon images: odd attempts use the
    # row's own image, even attempts the other one. Intel has a single image.
    EVEN = ("(endsWith(github.run_attempt, '2') || endsWith(github.run_attempt, '4') || "
            "endsWith(github.run_attempt, '6') || endsWith(github.run_attempt, '8') || "
            "endsWith(github.run_attempt, '0'))")
    RUNS_ON = "runs-on: ${{ matrix.retry_runner && " + EVEN + " && matrix.retry_runner || matrix.runner }}"

    def test_native_macos_retries_only_arm64_on_macos_15(self):
        self.assertEqual(1, MACOS.count(self.RUNS_ON))
        self.assertEqual(1, MACOS.count("retry_runner:"))
        self.assertRegex(MACOS, r"runner: macos-26\n\s+arch: arm64\n\s+timeout_minutes: 30\n\s+retry_runner: macos-15\n")

    def test_homebrew_retries_only_arm64_on_the_other_image(self):
        self.assertEqual(1, HOMEBREW.count(self.RUNS_ON))
        self.assertEqual(1, HOMEBREW.count("retry_runner:"))
        self.assertRegex(HOMEBREW, r"- runner: macos-15\n\s+arch: arm64\n\s+retry_runner: macos-26\n"
                                   r"\s+- runner: macos-15-intel\n\s+arch: x86_64\n")

    def test_even_attempts_are_exactly_the_even_numbers(self):
        # The workflow expression has no modulo, so it reads the last digit.
        digits = re.findall(r"endsWith\(github\.run_attempt, '(\d)'\)", self.EVEN)
        for attempt in range(1, 131):
            self.assertEqual(str(attempt)[-1] in digits, attempt % 2 == 0, attempt)

    def test_pinned_homebrew_builds_run_only_when_they_can_change(self):
        # The pinned legs compile the published tag. An app-only change skips both of them.
        self.assertIn("""source: ${{ fromJSON(inputs.pinned && '["checkout", "pinned"]' || '["checkout"]') }}""", HOMEBREW)
        self.assertEqual(2, len(re.findall(r"\n      pinned:\n(?:\s+#.*\n|\s+description: .*\n)*\s+type: boolean\n\s+default: true\n", HOMEBREW)))
        self.assertIn("pinned: ${{ needs.plan.outputs.homebrew_pinned == 'true' }}", PLAN)
        self.assertIn("homebrew_pinned: ${{ steps.pr.outputs.homebrew_pinned }}", PLAN)
        line = re.search(r"check_paths homebrew_pinned (.*?)\n(?=\s+check_paths)", PLAN, re.DOTALL).group(1)
        for path in ("Formula/", "scripts/homebrew-pin.py", "scripts/homebrew-intel-runtime.py",
                     "tests/check_macos_window.swift", ".github/workflows/dnsp-modern-homebrew.yml"):
            self.assertIn(path, line)
        # Sources of the app itself never select the pinned legs, only the checkout ones.
        for path in ("tools/native-macos/", "scripts/build-macos.sh", "VERSION", "packaging/macos/"):
            self.assertNotIn(path, line)
            self.assertIn(path, re.search(r"check_paths homebrew (.*?)\n(?=\s+#|\s+check_paths)", PLAN, re.DOTALL).group(1))

    def test_native_jobs_join_real_slices_and_the_plan_watches_the_merge(self):
        self.assertIn("run: bash tests/test_merge_universal.sh", MACOS)
        line = re.search(r"check_paths macos (.*?)\n(?=\s+check_paths)", PLAN, re.DOTALL).group(1)
        for path in ("scripts/merge-macos-universal.sh", "scripts/promote-notarized.py"):
            self.assertIn(path, line)
        self.assertLess(PLAN.index("run: bash scripts/merge-macos-universal.sh"), PLAN.index("run: bash scripts/apple-keychain.sh"))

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
