#!/usr/bin/env python3
"""Keep Formula/dnsp-modern.rb on one published, exact source revision.

  homebrew-pin.py check [TAG]        the pinned tag must still name the pinned commit
  homebrew-pin.py pin TAG            rewrite the formula to TAG and the commit it names
  homebrew-pin.py local-copy ...     write a formula copy that builds a local tarball

The formula installs from a tag and a full commit hash. Homebrew refuses a tag
that has moved, and `check` reports it before a user sees the failure.
"""

import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FORMULA = Path(__file__).resolve().parents[1] / "Formula" / "dnsp-modern.rb"
REMOTE = "https://github.com/fantuz/DNSProxy.git"
TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)-modern")
SHA = re.compile(r"[0-9a-f]{40}")
STANZA = re.compile(
    r'(?m)^  url "https://github\.com/fantuz/DNSProxy\.git",\n'
    r'      tag: +"(?P<tag>[^"]+)",\n'
    r'      revision: +"(?P<sha>[^"]+)"\n'
)


class PinError(RuntimeError):
    pass


def version(tag):
    match = TAG.fullmatch(tag)
    if not match:
        raise PinError(f"{tag!r} is not a release tag such as v4.13.0-modern")
    return tuple(int(part) for part in match.groups())


def dotted(tag):
    return ".".join(map(str, version(tag)))


def pinned(text):
    matches = list(STANZA.finditer(text))
    if len(matches) != 1:
        raise PinError(
            "Expected exactly one tag and revision url stanza in the formula"
        )
    match = matches[0]
    return match, match["tag"], match["sha"]


def git(*args, cwd=None):
    result = subprocess.run(
        ["git", *args], cwd=cwd, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise PinError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def resolve(tag, remote=REMOTE):
    """Return the commit that the published tag names and the VERSION it holds."""
    version(tag)
    with tempfile.TemporaryDirectory(prefix="homebrew-pin-") as work:
        git("init", "--quiet", work)
        git(
            "fetch",
            "--quiet",
            "--no-tags",
            "--depth=1",
            remote,
            f"refs/tags/{tag}",
            cwd=work,
        )
        commit = git("rev-parse", "FETCH_HEAD^{commit}", cwd=work)
        return commit, git("show", f"{commit}:VERSION", cwd=work)


def check(text, remote=REMOTE, tag=None):
    _, pinned_tag, pinned_sha = pinned(text)
    if tag is not None and tag != pinned_tag:
        raise PinError(f"The formula pins {pinned_tag}, not {tag}")
    if not SHA.fullmatch(pinned_sha):
        raise PinError(f"The pinned revision {pinned_sha!r} is not a full commit hash")
    commit, source_version = resolve(pinned_tag, remote)
    if commit != pinned_sha:
        raise PinError(
            f"Tag {pinned_tag} now names {commit}, but the formula pins {pinned_sha}"
        )
    if source_version != dotted(pinned_tag):
        raise PinError(
            f"VERSION is {source_version!r} at {pinned_tag}, expected {dotted(pinned_tag)}"
        )
    return pinned_tag, commit


def pin(text, tag, remote=REMOTE):
    match, old_tag, _ = pinned(text)
    if version(tag) < version(old_tag):
        raise PinError(f"The formula already pins {old_tag}, which is newer than {tag}")
    commit, source_version = resolve(tag, remote)
    if source_version != dotted(tag):
        raise PinError(
            f"VERSION is {source_version!r} at {tag}, expected {dotted(tag)}"
        )
    stanza = (
        'url "https://github.com/fantuz/DNSProxy.git",\n'
        f'      tag:      "{tag}",\n'
        f'      revision: "{commit}"\n'
    )
    return text[: match.start()] + "  " + stanza + text[match.end() :]


def local_copy(text, tarball):
    """Point a formula copy at a source tarball named dnsp-modern-X.Y.Z.tar.gz."""
    match, _, _ = pinned(text)
    tarball = Path(tarball).resolve()
    if not re.fullmatch(r"dnsp-modern-\d+\.\d+\.\d+\.tar\.gz", tarball.name):
        raise PinError(
            "Name the tarball dnsp-modern-X.Y.Z.tar.gz so Homebrew can read its version"
        )
    digest = hashlib.sha256(tarball.read_bytes()).hexdigest()
    stanza = f'  url "{tarball.as_uri()}"\n  sha256 "{digest}"\n'
    return text[: match.start()] + stanza + text[match.end() :]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--formula", type=Path, default=FORMULA)
    parser.add_argument(
        "--remote", default=REMOTE, help="Git remote that publishes the release tags"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("tag", nargs="?")
    commands.add_parser("pin").add_argument("tag")
    local = commands.add_parser("local-copy")
    local.add_argument("--tarball", required=True)
    local.add_argument("--output", required=True, type=Path)
    options = parser.parse_args(argv)
    try:
        text = options.formula.read_text()
        if options.command == "check":
            tag, commit = check(text, options.remote, options.tag)
            print(f"{tag} names {commit}; VERSION matches")
        elif options.command == "pin":
            result = pin(text, options.tag, options.remote)
            options.formula.write_text(result)
            print(
                f"Pinned {options.formula} to {options.tag}"
                if result != text
                else "Already pinned"
            )
        else:
            options.output.write_text(local_copy(text, options.tarball))
            print(f"Wrote {options.output}")
    except (PinError, OSError) as error:
        print(f"homebrew-pin: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
