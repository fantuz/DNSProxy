"""Run the release keychain step against stand-in tools: no identity, no Apple, no network."""
import base64
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIG = {
    "script": "scripts/apple-keychain.sh", "library": "scripts/apple_signing_lib.sh",
    "repository": "fantuz/DNSProxy", "ref": "refs/heads/master", "signer": "bash",
    # A notarizing pilot run: manual dispatch on protected master, no release commit named.
    "environment": {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF_PROTECTED": "true",
                    "DNSP_APPLE_MODE": "notarize"},
    "arguments": [],
    "refused": [{"GITHUB_REF": "refs/heads/feature"}, {"GITHUB_REF_PROTECTED": "false"},
                {"GITHUB_EVENT_NAME": "pull_request"}, {"GITHUB_EVENT_NAME": "push"},
                {"DNSP_APPLE_MODE": "publish"}, {"DNSP_APPLE_RELEASE": "d" * 40}, {"APPLE_API_KEY_P8": ""}],
}
SCRIPT = ROOT / CONFIG["script"]
LIBRARY = ROOT / CONFIG["library"]
SHA = "c" * 40
SECRET_NAMES = ("APPLE_CERTIFICATE_P12", "APPLE_CERTIFICATE_PASSWORD", "APPLE_API_KEY_P8",
                "APPLE_API_ISSUER", "APPLE_API_KEY_ID")
ORIGINAL_LIST = ["/Users/fixture/Library/Keychains/login.keychain-db", "/Volumes/Other Disk/team.keychain-db"]
SIGNER = CONFIG["signer"]

# Stand-ins log the subcommand only. No argument or environment value reaches the log.
TOOLS = {
    "uname": 'case ${1:-} in -m) echo arm64 ;; *) echo Darwin ;; esac\n',
    "git": 'echo "$GITHUB_SHA"\n',
    "shasum": 'echo "shasum" >> "$STUB_STATE/log"; cat > /dev/null; exit "${STUB_SHASUM_STATUS:-0}"\n',
    "curl": '''echo "curl" >> "$STUB_STATE/log"
while [[ $# -gt 1 && $1 != -o ]]; do shift; done
echo intermediate > "$2"
''',
    "security": '''echo "security $1" >> "$STUB_STATE/log"
list="$STUB_STATE/list"
case "$1" in
  create-keychain) : > "${@: -1}" ;;
  delete-keychain) rm -f "$2"; { grep -v -x -F -e "$2" "$list" || true; } > "$list.new"; mv "$list.new" "$list" ;;
  list-keychains)
    if [[ " $* " == *" -s "* || " $* " == *" -s" ]]; then
      while [[ $1 != -s ]]; do shift; done; shift
      : > "$list"; for entry in "$@"; do echo "$entry" >> "$list"; done
    else
      while IFS= read -r entry; do printf '    "%s"\\n' "$entry"; done < "$list"
    fi ;;
  import) [[ $2 == *identity.p12 ]] && exit "${STUB_IMPORT_STATUS:-0}" ;;
  find-identity)
    [[ -n ${STUB_NO_IDENTITY:-} ]] || echo "  1) $APPLE_SIGN_ID \\"Developer ID Application: Fixture (TEAMID1234)\\"" ;;
esac
exit 0
''',
    "xcrun": '''echo "xcrun $1 $2" >> "$STUB_STATE/log"
while [[ $# -gt 1 && $1 != --key ]]; do shift; done
cp "$2" "$STUB_STATE/key-given-to-notarytool"
exit "${STUB_NOTARY_STATUS:-0}"
''',
    # Stands in for the signing program: record what it would inherit.
    SIGNER: '''echo "signer" >> "$STUB_STATE/log"
env | sed -n 's/^\\(APPLE_[A-Z0-9_]*\\)=.*/\\1/p' | sort > "$STUB_STATE/names-seen-by-signer"
cp "$STUB_STATE/list" "$STUB_STATE/list-seen-by-signer"
ls -lR "$RUNNER_TEMP" > "$STUB_STATE/listing"
[[ -f $APPLE_KEYCHAIN ]] && : > "$STUB_STATE/keychain-present"
exit "${STUB_SIGNER_STATUS:-0}"
''',
}


def key_fixture():
    """A throwaway P-256 key in the PKCS#8 PEM form of an App Store Connect .p8 file."""
    curve = subprocess.run(["openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout"],
                           check=True, capture_output=True)
    pem = subprocess.run(["openssl", "pkcs8", "-topk8", "-nocrypt"], input=curve.stdout, check=True,
                         capture_output=True).stdout.decode()
    assert pem.startswith("-----BEGIN PRIVATE KEY-----\n") and pem.endswith("-----END PRIVATE KEY-----\n")
    return pem


def encoded(data):
    return base64.b64encode(data if isinstance(data, bytes) else data.encode()).decode()


@unittest.skipIf(os.name == "nt", "the keychain step is a bash script for hosted Macs")
class KeychainStepTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tools, self.state, self.runner = (self.work / name for name in ("tools", "state", "runner temp"))
        for folder in (self.tools, self.state, self.runner):
            folder.mkdir()
        for name, body in TOOLS.items():
            self.tool(name, body)
        probe = subprocess.run(["base64", "-D"], input=b"Zml4dHVyZQ==", capture_output=True)
        if probe.returncode or probe.stdout != b"fixture":
            # GNU base64 spells the macOS -D as -d.
            self.tool("base64", f'[[ $1 == -D ]] && shift && exec {shutil.which("base64")} -d "$@"\n'
                                f'exec {shutil.which("base64")} "$@"\n')
        (self.state / "list").write_text("".join(entry + "\n" for entry in ORIGINAL_LIST))
        (self.state / "log").touch()
        self.pem = key_fixture()
        self.p12 = b"\x30\x82" + os.urandom(64)
        self.password = "fixture-" + os.urandom(8).hex()

    def tool(self, name, body):
        path = self.tools / name
        path.write_text("#!/bin/bash\n" + body)
        path.chmod(0o755)

    def run_step(self, **changes):
        env = {
            "PATH": f"{self.tools}:/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", "HOME": str(self.work),
            "STUB_STATE": str(self.state), "RUNNER_TEMP": str(self.runner), "GITHUB_ACTIONS": "true",
            "GITHUB_REPOSITORY": CONFIG["repository"], "GITHUB_REF": CONFIG["ref"], "GITHUB_SHA": SHA,
            "APPLE_SIGN_ID": "AB" * 20, "APPLE_TEAM_ID": "TEAMID1234",
            "APPLE_CERTIFICATE_P12": encoded(self.p12), "APPLE_CERTIFICATE_PASSWORD": self.password,
            "APPLE_API_KEY_P8": encoded(self.pem), "APPLE_API_ISSUER": "issuer-" + os.urandom(6).hex(),
            "APPLE_API_KEY_ID": "KEY" + os.urandom(4).hex().upper(),
        }
        env.update(CONFIG["environment"])
        env.update(changes)
        env = {name: value for name, value in env.items() if value is not None}
        self.env = env
        return subprocess.run(["/bin/bash", str(SCRIPT), *CONFIG["arguments"]], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=60)

    def log(self):
        return (self.state / "log").read_text().splitlines()

    def reset(self):
        (self.state / "log").write_text("")
        for stale in ("names-seen-by-signer", "keychain-present", "key-given-to-notarytool", "listing"):
            (self.state / stale).unlink(missing_ok=True)

    def assert_cleaned(self, result):
        """Whatever happened, nothing private is left and the search list is the user's own again."""
        self.assertEqual(list(self.runner.iterdir()), [], "temporary signing folder was left behind")
        self.assertEqual((self.state / "list").read_text().splitlines(), ORIGINAL_LIST)
        output = result.stdout + result.stderr
        for name in SECRET_NAMES:
            if name in self.env:
                self.assertNotIn(self.env[name], output, name + " value was printed")
        for private in (self.password, self.pem.splitlines()[1]):
            self.assertNotIn(private, output)
            self.assertNotIn(private, (self.state / "log").read_text())

    def test_accepted_encodings_reach_the_signer_without_private_values(self):
        for label, p8 in (("Base64 of the .p8 file", encoded(self.pem)), ("raw PEM", self.pem),
                          ("raw PEM without a final newline", self.pem.rstrip("\n")),
                          ("Base64 of a CRLF .p8 file", encoded(self.pem.replace("\n", "\r\n")))):
            with self.subTest(p8=label):
                self.reset()
                result = self.run_step(APPLE_API_KEY_P8=p8)
                self.assertEqual(result.returncode, 0, result.stderr)
                given = (self.state / "key-given-to-notarytool").read_text()
                self.assertEqual(given.replace("\r\n", "\n"), self.pem)
                # The signer inherits only the public identity and the keychain path.
                self.assertEqual((self.state / "names-seen-by-signer").read_text().split(),
                                 ["APPLE_KEYCHAIN", "APPLE_SIGN_ID", "APPLE_TEAM_ID"])
                self.assertTrue((self.state / "keychain-present").exists())
                seen = (self.state / "list-seen-by-signer").read_text().splitlines()
                self.assertTrue(seen[0].startswith(str(self.runner)) and seen[0].endswith(".keychain-db"))
                self.assertEqual(seen[1:], ORIGINAL_LIST)
                log = self.log()
                self.assertLess(log.index("security create-keychain"), log.index("xcrun notarytool store-credentials"))
                # Cleanup gives the search list back, then removes the keychain.
                self.assertEqual(log[-3:], ["signer", "security list-keychains", "security delete-keychain"])
                # The imported identity and the API key file are gone before the signer runs.
                listing = (self.state / "listing").read_text()
                for gone in ("identity.p12", "notary.p8"):
                    self.assertNotIn(gone, listing, gone + " outlived its import")
                self.assert_cleaned(result)

    def test_wrong_encodings_are_refused_before_a_keychain_or_any_host(self):
        lines = self.pem.splitlines()
        cases = {
            "P12 is not Base64": ({"APPLE_CERTIFICATE_P12": "not base64 at all!"}, "APPLE_CERTIFICATE_P12"),
            "P12 is Base64 of something else": ({"APPLE_CERTIFICATE_P12": encoded(self.pem)}, "APPLE_CERTIFICATE_P12"),
            "P12 holds the raw PEM key": ({"APPLE_CERTIFICATE_P12": self.pem}, "APPLE_CERTIFICATE_P12"),
            "P8 is Base64 of a .p12": ({"APPLE_API_KEY_P8": encoded(self.p12)}, "APPLE_API_KEY_P8"),
            "P8 is Base64 of Base64": ({"APPLE_API_KEY_P8": encoded(encoded(self.pem))}, "APPLE_API_KEY_P8"),
            "P8 lost its last line": ({"APPLE_API_KEY_P8": "\n".join(lines[:-1])}, "APPLE_API_KEY_P8"),
            "P8 has no key body": ({"APPLE_API_KEY_P8": lines[0] + "\n" + lines[-1] + "\n"}, "APPLE_API_KEY_P8"),
            "P8 body is not a key": ({"APPLE_API_KEY_P8": "\n".join([lines[0], encoded(os.urandom(90)), lines[-1], ""])},
                                     "APPLE_API_KEY_P8"),
            "P8 is another kind of PEM": ({"APPLE_API_KEY_P8": self.pem.replace("PRIVATE KEY", "CERTIFICATE")},
                                          "APPLE_API_KEY_P8"),
        }
        for label, (change, named) in cases.items():
            with self.subTest(case=label):
                self.reset()
                result = self.run_step(**change)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(named, result.stderr)
                self.assertEqual(self.log(), ["security delete-keychain"], "only cleanup may run")
                self.assert_cleaned(result)

    def test_every_later_failure_still_removes_the_keychain_and_restores_the_list(self):
        failures = {
            "intermediate download changed": ({"STUB_SHASUM_STATUS": "1"}, None),
            "P12 password or file refused": ({"STUB_IMPORT_STATUS": "1"}, None),
            "identity missing from the P12": ({"STUB_NO_IDENTITY": "1"}, "No matching Developer ID Application"),
            "Apple refuses the API key": ({"STUB_NOTARY_STATUS": "1"}, None),
            "signing or Apple acceptance fails": ({"STUB_SIGNER_STATUS": "3"}, None),
        }
        for label, (change, message) in failures.items():
            with self.subTest(failure=label):
                self.reset()
                result = self.run_step(**change)
                self.assertNotEqual(result.returncode, 0)
                if message:
                    self.assertIn(message, result.stderr)
                self.assertEqual(self.log()[-1], "security delete-keychain")
                if "SIGNER" not in "".join(change):
                    self.assertFalse((self.state / "names-seen-by-signer").exists(), "signer ran after a failure")
                self.assert_cleaned(result)

    def test_anything_but_the_reviewed_release_is_refused_before_reading_a_secret(self):
        for change in CONFIG["refused"] + [{"GITHUB_REPOSITORY": "someone/fork"}, {"GITHUB_ACTIONS": ""},
                                           {"APPLE_SIGN_ID": "not-a-fingerprint"}, {"APPLE_TEAM_ID": "short"},
                                           {"APPLE_CERTIFICATE_P12": ""}, {"APPLE_CERTIFICATE_PASSWORD": ""}]:
            with self.subTest(change=change):
                self.reset()
                result = self.run_step(**change)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.log(), [], "no tool may run")
                self.assertEqual(list(self.runner.iterdir()), [])

    def test_private_files_are_owner_only_while_they_exist(self):
        result = self.run_step()
        self.assertEqual(result.returncode, 0, result.stderr)
        entries = [line for line in (self.state / "listing").read_text().splitlines() if line[:1] in ("-", "d")]
        self.assertGreaterEqual(len(entries), 2)
        for line in entries:
            self.assertEqual(line[4:10], "------", "group or others can reach: " + line)
        self.assert_cleaned(result)

    def test_sign_only_pilot_needs_no_api_key_and_contacts_no_notary(self):
        result = self.run_step(DNSP_APPLE_MODE="sign", APPLE_API_KEY_P8=None, APPLE_API_ISSUER=None,
                               APPLE_API_KEY_ID=None)
        self.assertEqual(result.returncode, 0, result.stderr)
        log = self.log()
        self.assertFalse([entry for entry in log if entry.startswith("xcrun")])
        self.assertFalse((self.state / "key-given-to-notarytool").exists())
        self.assertEqual(log[-3:], ["signer", "security list-keychains", "security delete-keychain"])
        self.assertEqual((self.state / "names-seen-by-signer").read_text().split(),
                         ["APPLE_KEYCHAIN", "APPLE_SIGN_ID", "APPLE_TEAM_ID"])
        # A wrong .p12 is still refused first, and an API key is not looked at.
        self.reset()
        refused = self.run_step(DNSP_APPLE_MODE="sign", APPLE_CERTIFICATE_P12=encoded(self.pem),
                                APPLE_API_KEY_P8="not a key")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("APPLE_CERTIFICATE_P12", refused.stderr)
        self.assertEqual(self.log(), ["security delete-keychain"])
        self.assert_cleaned(refused)

class LibraryTests(unittest.TestCase):
    """The same helpers against the real macOS tools, where a hosted Mac runs this file."""

    def call(self, body, **env):
        return subprocess.run(["/bin/bash", "-euo", "pipefail", "-c", f'. "{LIBRARY}"\n{body}'],
                              capture_output=True, text=True, timeout=60, env={**os.environ, **env})

    @unittest.skipUnless(sys.platform == "darwin", "needs the macOS base64, od, awk and openssl")
    def test_macos_tools_decode_exactly_the_documented_forms(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "decoded"
            pem, p12 = key_fixture(), b"\x30\x82" + os.urandom(64)
            for value in (encoded(pem), pem):
                self.assertEqual(self.call('decode_p8 "$VALUE" "$OUT"', VALUE=value, OUT=str(out)).returncode, 0)
                self.assertEqual(out.read_text(), pem)
            self.assertEqual(self.call('decode_p12 "$VALUE" "$OUT"', VALUE=encoded(p12), OUT=str(out)).returncode, 0)
            self.assertEqual(hashlib.sha256(out.read_bytes()).digest(), hashlib.sha256(p12).digest())
            lines = pem.splitlines()
            garbage = "\n".join([lines[0], encoded(os.urandom(90)), lines[-1], ""])
            for function, value in (("decode_p8", encoded(p12)), ("decode_p8", encoded(encoded(pem))),
                                    ("decode_p8", garbage), ("decode_p12", pem), ("decode_p12", encoded(pem))):
                refused = self.call(f'{function} "$VALUE" "$OUT"', VALUE=value, OUT=str(out))
                self.assertNotEqual(refused.returncode, 0)
                self.assertIn("APPLE_", refused.stderr)

    @unittest.skipUnless(sys.platform == "darwin" and os.environ.get("GITHUB_ACTIONS") == "true",
                         "changes the keychain search list, so only on a disposable hosted Mac")
    def test_real_search_list_gains_the_keychain_and_gets_its_entries_back(self):
        listing = ["/usr/bin/security", "list-keychains", "-d", "user"]
        before = subprocess.check_output(listing, text=True)
        with tempfile.TemporaryDirectory() as temp:
            keychain, saved = Path(temp) / "fixture with space.keychain-db", Path(temp) / "saved"
            subprocess.run(["/usr/bin/security", "create-keychain", "-p", os.urandom(16).hex(), keychain], check=True)
            try:
                added = self.call('keychain_search_list_prepend "$KEYCHAIN" "$SAVED"; security list-keychains -d user',
                                  KEYCHAIN=str(keychain), SAVED=str(saved))
                self.assertEqual(added.returncode, 0, added.stderr)
                during = [line.strip().strip('"') for line in added.stdout.splitlines() if line.strip()]
                self.assertTrue(os.path.samefile(during[0], keychain))
                self.assertEqual(during[1:], [line.strip().strip('"') for line in before.splitlines() if line.strip()])
            finally:
                restored = self.call('keychain_search_list_restore "$SAVED"', SAVED=str(saved))
                subprocess.run(["/usr/bin/security", "delete-keychain", keychain], check=False)
            self.assertEqual(restored.returncode, 0, restored.stderr)
        self.assertEqual(subprocess.check_output(listing, text=True), before)


class ContractTests(unittest.TestCase):
    def test_step_checks_encodings_first_and_changes_the_search_list_only_through_the_helpers(self):
        script = SCRIPT.read_text()
        order = ["decode_p12 ", "decode_p8 ", "unset APPLE_CERTIFICATE_P12 APPLE_CERTIFICATE_PASSWORD APPLE_API_KEY_P8",
                 "curl ", "security create-keychain", "keychain_search_list_prepend", "notarytool store-credentials",
                 "unset APPLE_API_ISSUER APPLE_API_KEY_ID"]
        positions = [script.index(step) for step in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("trap cleanup EXIT", script)
        self.assertIn("keychain_search_list_restore", script)
        self.assertNotIn("list-keychains -d user -s", script, "the search list may only change through the helpers")
        self.assertNotIn("base64 -D", script, "secrets are decoded only by the checked helpers")
        for source in (script, LIBRARY.read_text()):
            self.assertNotIn("set -x", source.replace("set +x", ""))


if __name__ == "__main__":
    unittest.main()
