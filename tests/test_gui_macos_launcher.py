"""Independent GTK source fixtures and the native-only macOS archive."""

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "tools/desktop-gui/dnsp-gui-macos"


def resource_manifest(app):
    return {
        path.relative_to(app).as_posix(): (
            hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        )
        for path in app.rglob("*")
    }


@unittest.skipIf(sys.platform == "win32", "POSIX launcher fixtures")
class SourceMacGuiLauncherTests(unittest.TestCase):
    """The optional source launcher is never copied into the release."""

    @contextmanager
    def fixture(self):
        with tempfile.TemporaryDirectory(prefix="DNSProxy GUI launcher ") as temporary:
            root = Path(temporary)
            commands, source, prefix = (
                root / "commands",
                root / "GUI source",
                root / "Homebrew prefix",
            )
            for path in (commands, source, prefix / "bin"):
                path.mkdir(parents=True)
            launcher = source / "dnsp-gui-macos"
            shutil.copyfile(LAUNCHER, launcher)
            for name, variable in (
                ("uname", "TEST_UNAME"),
                ("brew", "TEST_BREW_PREFIX"),
            ):
                path = commands / name
                path.write_text(f"#!/bin/sh\nprintf '%s\\n' \"${variable}\"\n")
                path.chmod(0o755)
            environment = dict(
                os.environ,
                PATH=str(commands) + os.pathsep + os.defpath,
                TEST_UNAME="Darwin",
                TEST_BREW_PREFIX=str(prefix),
                TEST_GUI_ARGV=str(root / "argv.json"),
            )
            yield root, launcher, prefix, environment

    def python(self, path, *, valid=True, failure=""):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"#!{sys.executable}\n"
            "import json,os,sys\nfrom pathlib import Path\n"
            'if sys.argv[1:3] == ["-B", "-c"]:\n'
            f"    sys.stderr.write({failure!r})\n"
            f"    raise SystemExit({0 if valid else 1})\n"
            'Path(os.environ["TEST_GUI_ARGV"]).write_text(json.dumps('
            '{"argv":sys.argv[1:],"executable":sys.argv[0],"PATH":os.environ["PATH"]}))\n'
        )
        path.chmod(0o755)

    def real_python(self, root, prefix, environment, *, gtk_available=True):
        selected = prefix / "bin/python3"
        selected.symlink_to(sys.executable)
        runtime = root / "runtime"
        (runtime / "gi/repository").mkdir(parents=True)
        require_version = (
            "pass" if gtk_available else "raise ValueError('GTK unavailable')"
        )
        (runtime / "gi/__init__.py").write_text(
            f"def require_version(*args):\n    {require_version}\n"
        )
        (runtime / "gi/repository/__init__.py").write_text("Gtk = None\n")
        (runtime / "cairo.py").write_text("")
        environment["PYTHONPATH"] = str(runtime)
        for variable in (
            "PYTHONDONTWRITEBYTECODE",
            "PYTHONPYCACHEPREFIX",
            "PYTHONSAFEPATH",
        ):
            environment.pop(variable, None)
        return selected

    @staticmethod
    def run_launcher(launcher, environment, *arguments):
        return subprocess.run(
            ["/bin/sh", str(launcher), *arguments],
            env=environment,
            text=True,
            capture_output=True,
            timeout=5,
        )

    def test_source_launcher_preserves_paths_arguments_and_environment(self):
        with self.fixture() as (root, launcher, prefix, environment):
            self.python(prefix / "bin/python3")
            arguments = [
                "--binary",
                "/a path/dnsp-modern",
                "--metrics-port",
                "9090",
                "--example",
                "an apostrophe's value; $(not-a-command)",
            ]
            result = self.run_launcher(launcher, environment, *arguments)
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads((root / "argv.json").read_text())
            self.assertEqual(
                record["argv"],
                ["-B", str((launcher.parent / "dnsp-gui.py").resolve()), *arguments],
            )
            self.assertEqual(record["PATH"], environment["PATH"])

    def test_finder_reports_the_compatible_python_with_its_full_path(self):
        with self.fixture() as (root, launcher, prefix, environment):
            selected = prefix / "bin/python3"
            self.python(selected)
            result = self.run_launcher(launcher, environment, "--print-python")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, str(selected) + "\n")
            self.assertFalse((root / "argv.json").exists())

    def test_python_check_uses_the_selected_interpreter_without_inserting_gui(self):
        with self.fixture() as (root, launcher, prefix, environment):
            self.python(prefix / "bin/python3")
            arguments = [
                "/a path/test script.py",
                "--binary",
                "/another path/dnsp-modern",
            ]
            result = self.run_launcher(
                launcher, environment, "--python-check", *arguments
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                json.loads((root / "argv.json").read_text())["argv"],
                ["-B", *arguments],
            )

    def test_terminal_launches_leave_app_resources_unchanged(self):
        for python_check in (False, True):
            with (
                self.subTest(python_check=python_check),
                self.fixture() as (
                    root,
                    _,
                    prefix,
                    environment,
                ),
            ):
                app = root / "DNSProxy.app"
                gui = app / "Contents/Resources/gui"
                gui.mkdir(parents=True)
                launcher = gui / "dnsp-gui-macos"
                shutil.copyfile(LAUNCHER, launcher)
                script = gui / "dnsp-gui.py"
                script.write_text("from sealed_fixture import VALUE\nprint(VALUE)\n")
                (gui / "sealed_fixture.py").write_text(
                    "VALUE = 'desktop module loaded'\n"
                )

                # Use a real interpreter and imports. Only GTK is stubbed so the
                # signed-resource invariant can be checked on any POSIX host.
                self.real_python(root, prefix, environment)
                before = resource_manifest(app)
                arguments = ("--python-check", str(script)) if python_check else ()
                result = self.run_launcher(launcher, environment, *arguments)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "desktop module loaded\n")
                self.assertEqual(resource_manifest(app), before)

    def test_direct_python_help_leaves_actual_app_sources_unchanged(self):
        with tempfile.TemporaryDirectory(prefix="DNSProxy direct Python ") as temporary:
            root = Path(temporary)
            app = root / "DNSProxy.app"
            gui = app / "Contents/Resources/gui"
            gui.mkdir(parents=True)
            for source in LAUNCHER.parent.glob("*.py"):
                shutil.copyfile(source, gui / source.name)
            environment = os.environ.copy()
            for variable in (
                "PYTHONDONTWRITEBYTECODE",
                "PYTHONPYCACHEPREFIX",
                "PYTHONSAFEPATH",
                "PYTHONPATH",
            ):
                environment.pop(variable, None)
            before = resource_manifest(app)
            # Deliberately use neither -B nor the shell launcher: even --help
            # imports real bundled modules before argparse handles the option.
            result = subprocess.run(
                [sys.executable, str(gui / "dnsp-gui.py"), "--help"],
                cwd=root,
                env=environment,
                text=True,
                capture_output=True,
                timeout=5,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--metrics-port", result.stdout)
            self.assertIn("--binary", result.stdout)
            self.assertEqual(resource_manifest(app), before)

    def test_runtime_probes_do_not_write_a_cache_prefix_inside_the_app(self):
        for option in ("--print-python", "--diagnose"):
            for gtk_available in (True, False):
                with (
                    self.subTest(option=option, gtk_available=gtk_available),
                    self.fixture() as (root, _, prefix, environment),
                ):
                    app = root / "DNSProxy.app"
                    gui = app / "Contents/Resources/gui"
                    gui.mkdir(parents=True)
                    launcher = gui / "dnsp-gui-macos"
                    shutil.copyfile(LAUNCHER, launcher)
                    selected = self.real_python(
                        root, prefix, environment, gtk_available=gtk_available
                    )
                    # An explicitly configured cache prefix can target the app
                    # even though the probed GTK modules live outside it.
                    cache = app / "Contents/Resources/python-cache"
                    environment["PYTHONPYCACHEPREFIX"] = str(cache)
                    before = resource_manifest(app)
                    result = self.run_launcher(launcher, environment, option)
                    expected = (
                        4 if option == "--print-python" and not gtk_available else 0
                    )
                    self.assertEqual(result.returncode, expected, result.stderr)
                    if option == "--print-python":
                        self.assertEqual(
                            result.stdout, str(selected) + "\n" if gtk_available else ""
                        )
                    else:
                        self.assertIn(
                            "DNSProxy macOS desktop launcher report", result.stdout
                        )
                        self.assertIn(
                            f"GTK Python: {selected}"
                            if gtk_available
                            else "GTK Python: none;",
                            result.stdout,
                        )
                    self.assertEqual(resource_manifest(app), before)
                    self.assertFalse(cache.exists())

    def test_missing_bindings_fall_back_to_a_compatible_versioned_python(self):
        with self.fixture() as (root, launcher, prefix, environment):
            self.python(prefix / "bin/python3", valid=False)
            versioned = prefix / "opt/python@3.14/bin/python3.14"
            self.python(versioned)
            result = self.run_launcher(launcher, environment, "--demo")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                json.loads((root / "argv.json").read_text())["executable"],
                str(versioned),
            )

    def test_missing_runtime_and_incomplete_python_check_are_actionable(self):
        with self.fixture() as (_, launcher, prefix, environment):
            result = self.run_launcher(launcher, environment)
            self.assertEqual(result.returncode, 4)
            self.assertIn("brew install gtk4 pygobject3", result.stderr)
            self.python(prefix / "bin/python3")
            result = self.run_launcher(launcher, environment, "--python-check")
            self.assertEqual(result.returncode, 2)
            self.assertIn("requires a Python script or option", result.stderr)

    def test_unusable_pythons_are_listed_with_the_error_that_rejected_them(self):
        with self.fixture() as (_, launcher, prefix, environment):
            traceback = (
                "Traceback (most recent call last):\n"
                '  File "<string>", line 1, in <module>\n'
                "ModuleNotFoundError: No module named 'gi'\n"
            )
            default = prefix / "bin/python3"
            versioned = prefix / "opt/python@3.14/bin/python3.14"
            self.python(default, valid=False, failure=traceback)
            self.python(versioned, valid=False)
            result = self.run_launcher(launcher, environment, "--print-python")
            self.assertEqual(result.returncode, 4)
            self.assertEqual(result.stdout, "")
            self.assertIn("Checked:", result.stderr)
            self.assertIn(
                f"{default}: ModuleNotFoundError: No module named 'gi'", result.stderr
            )
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn(f"{versioned}: import failed", result.stderr)

    @unittest.skipIf(
        any(
            Path(path).exists()
            for path in ("/opt/homebrew/bin/brew", "/usr/local/bin/brew")
        ),
        "A real Homebrew installation is present",
    )
    def test_missing_homebrew_has_its_own_status_and_message(self):
        with self.fixture() as (root, launcher, prefix, environment):
            (root / "commands/brew").unlink()
            self.python(prefix / "bin/python3")
            result = self.run_launcher(launcher, environment, "--print-python")
            self.assertEqual(result.returncode, 3)
            self.assertEqual(result.stdout, "")
            self.assertIn("https://brew.sh", result.stderr)
            self.assertIn("brew install gtk4 pygobject3", result.stderr)

    def test_diagnose_reports_the_selection_and_never_starts_the_gui(self):
        with self.fixture() as (root, launcher, prefix, environment):
            selected = prefix / "bin/python3"
            self.python(selected)
            result = self.run_launcher(launcher, environment, "--diagnose")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("DNSProxy macOS desktop launcher report", result.stdout)
            self.assertIn(
                f"Launcher: {launcher.parent.resolve()}/dnsp-gui-macos", result.stdout
            )
            self.assertIn(
                f"Homebrew: {root / 'commands/brew'} (prefix {prefix})", result.stdout
            )
            self.assertIn(f"GTK Python: {selected}", result.stdout)
            self.assertFalse((root / "argv.json").exists())

    def test_diagnose_still_reports_when_no_runtime_is_usable(self):
        with self.fixture() as (_, launcher, prefix, environment):
            python = prefix / "bin/python3"
            self.python(python, valid=False, failure="ImportError: dlopen failed\n")
            result = self.run_launcher(launcher, environment, "--diagnose")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "GTK Python: none; run: brew install gtk4 pygobject3", result.stdout
            )
            self.assertIn(f"{python}: ImportError: dlopen failed", result.stdout)

    def test_diagnose_describes_a_quarantined_app_with_a_broken_seal(self):
        with self.fixture() as (root, _, prefix, environment):
            gui = root / "Applications/DNSProxy.app/Contents/Resources/gui"
            gui.mkdir(parents=True)
            launcher = gui / "dnsp-gui-macos"
            shutil.copyfile(LAUNCHER, launcher)
            helper = root / "Applications/DNSProxy.app/Contents/Helpers/dnsp-modern"
            helper.parent.mkdir(parents=True)
            helper.write_text("#!/bin/sh\necho 'dnsp-modern 9.9.9'\n")
            helper.chmod(0o755)
            for name, body in (
                ("xattr", "exit 0"),
                (
                    "codesign",
                    "echo 'a sealed resource is missing or invalid' >&2; exit 1",
                ),
            ):
                fake = root / "commands" / name
                fake.write_text(f"#!/bin/sh\n{body}\n")
                fake.chmod(0o755)
            self.python(prefix / "bin/python3")
            result = self.run_launcher(launcher, environment, "--diagnose")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("DNSProxy.app\n", result.stdout)
            self.assertIn(
                "Bundle seal: FAILED (a sealed resource is missing or invalid)",
                result.stdout,
            )
            self.assertIn("Download quarantine: present", result.stdout)
            self.assertIn("Resolver: dnsp-modern 9.9.9", result.stdout)

    def test_diagnose_flags_a_gatekeeper_translocated_app(self):
        with self.fixture() as (root, _, prefix, environment):
            app = root / "AppTranslocation/0000-ABCD/d/DNSProxy.app"
            gui = app / "Contents/Resources/gui"
            gui.mkdir(parents=True)
            launcher = gui / "dnsp-gui-macos"
            shutil.copyfile(LAUNCHER, launcher)
            self.python(prefix / "bin/python3")
            result = self.run_launcher(launcher, environment, "--diagnose")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("randomized read-only copy", result.stdout)
            self.assertIn("Resolver: not found next to the launcher", result.stdout)

    def test_non_macos_diagnostic_does_not_launch_a_runtime(self):
        with self.fixture() as (root, launcher, prefix, environment):
            self.python(prefix / "bin/python3")
            environment["TEST_UNAME"] = "Linux"
            result = self.run_launcher(launcher, environment)
            self.assertEqual(result.returncode, 2)
            self.assertIn("requires macOS", result.stderr)
            self.assertFalse((root / "argv.json").exists())


class PackagedCommandTests(unittest.TestCase):
    def test_command_uses_only_the_adjacent_native_launcher(self):
        command = (ROOT / "packaging/macos/Start-DNSProxy-GUI.command").read_text()
        self.assertIn(command.splitlines()[0], {"#!/bin/sh", "#!/bin/bash"})
        self.assertIn("DNSProxy.app/Contents/MacOS/DNSProxy", command)
        self.assertIn('"$@"', command)
        self.assertNotRegex(command.lower(), r"\b(brew|python[0-9.]*|dnsp-gui-macos)\b")

    @unittest.skipIf(sys.platform == "win32", "POSIX launcher fixture")
    def test_packaged_command_preserves_arguments_from_another_directory(self):
        with tempfile.TemporaryDirectory(prefix="DNSProxy portable GUI ") as temporary:
            root = Path(temporary) / "portable bundle"
            handoff = root / "DNSProxy.app/Contents/MacOS/DNSProxy"
            handoff.parent.mkdir(parents=True)
            command = root / "Start-DNSProxy-GUI.command"
            shutil.copyfile(
                ROOT / "packaging/macos/Start-DNSProxy-GUI.command", command
            )
            log = root / "argv.json"
            handoff.write_text(
                f"#!{sys.executable}\nimport json,sys\nfrom pathlib import Path\n"
                f"Path({str(log)!r}).write_text(json.dumps(sys.argv[1:]))\n"
            )
            handoff.chmod(0o755)
            arguments = [
                "--metrics-port",
                "9110",
                "an apostrophe's value; $(not-a-command)",
            ]
            result = subprocess.run(
                ["/bin/bash", str(command), *arguments],
                cwd=temporary,
                env=dict(os.environ, PATH="/usr/bin:/bin:/usr/sbin:/sbin"),
                text=True,
                capture_output=True,
                timeout=5,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(log.read_text()), arguments)


@unittest.skipUnless(
    sys.platform == "darwin" and os.environ.get("DNSP_TEST_BINARY"),
    "Requires the extracted native macOS archive",
)
class NativeMacGuiPackageTests(unittest.TestCase):
    def test_payload_checksums_and_launcher_from_another_directory(self):
        root = Path(os.environ["DNSP_TEST_BINARY"]).resolve().parent
        expected = {
            "Start-DNSProxy-GUI.command",
            "MACOS-GUI.md",
            "DNSProxy.app/Contents/MacOS/DNSProxy",
            "DNSProxy.app/Contents/Helpers/dnsp-modern",
            "DNSProxy.app/Contents/Resources/MACOS-GUI.md",
        }
        found = set()
        for line in (root / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ", 1)
            relative = PurePosixPath(name)
            self.assertFalse(relative.is_absolute())
            self.assertNotIn("..", relative.parts)
            found.add(relative.as_posix().removeprefix("./"))
            self.assertEqual(
                hashlib.sha256((root / name).read_bytes()).hexdigest(), digest, name
            )
        self.assertTrue(expected <= found, expected - found)
        actual = {
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file() and path.name != "SHA256SUMS"
        }
        self.assertEqual(found, actual)
        self.assertTrue(os.access(root / "Start-DNSProxy-GUI.command", os.X_OK))
        self.assertFalse((root / "gui").exists())
        self.assertFalse(list(root.rglob("*.py")))
        app = root / "DNSProxy.app"
        self.assertFalse((app / "Contents/Resources/gui").exists())
        for item in app.rglob("*"):
            self.assertFalse(item.is_symlink(), item)
            self.assertNotIn(item.suffix.lower(), {".py", ".pyc", ".pyo", ".sh"}, item)
            if item.is_file() and os.access(item, os.X_OK):
                self.assertIn(
                    item.relative_to(app).as_posix(),
                    {"Contents/MacOS/DNSProxy", "Contents/Helpers/dnsp-modern"},
                )
        command = root / "Start-DNSProxy-GUI.command"
        self.assertEqual(
            command.read_bytes(),
            (ROOT / "packaging/macos/Start-DNSProxy-GUI.command").read_bytes(),
        )
        env = dict(os.environ, PATH="/usr/bin:/bin:/usr/sbin:/sbin")
        with tempfile.TemporaryDirectory() as current:
            result = subprocess.run(
                [command, "--help"],
                cwd=current,
                env=env,
                text=True,
                capture_output=True,
                timeout=15,
            )
            for args in (
                ["--gtk"],
                ["--binary", "/untrusted/resolver"],
                ["--metrics-port", "0"],
            ):
                with self.subTest(args=args):
                    rejected = subprocess.run(
                        [command, *args],
                        cwd=current,
                        env=env,
                        capture_output=True,
                        timeout=15,
                    )
                    self.assertEqual(rejected.returncode, 2)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--metrics-port", result.stdout)
        self.assertIn("--diagnose", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
