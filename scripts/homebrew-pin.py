#!/usr/bin/env python3
"""Keep Formula/dnsp-modern.rb on one published, exact source revision.

  homebrew-pin.py check [TAG]        the pinned tag must still name the pinned commit
  homebrew-pin.py pin TAG            rewrite the formula to TAG and the commit it names
  homebrew-pin.py reconcile          pin the newest published release on a branch
  homebrew-pin.py local-copy ...     write a formula copy that builds a local tarball

The formula installs from a tag and a full commit hash. Homebrew refuses a tag
that has moved, and `check` reports it before a user sees the failure.

`reconcile` is what the release workflow runs. It never touches the default
branch, which only accepts pull requests that pass the required checks. It
pushes one formula-only commit to automation/homebrew-TAG, ready for a pull
request.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FORMULA_PATH = "Formula/dnsp-modern.rb"
FORMULA = Path(__file__).resolve().parents[1] / FORMULA_PATH
REPOSITORY = "fantuz/DNSProxy"
REMOTE = f"https://github.com/{REPOSITORY}.git"
BRANCH_PREFIX = "automation/homebrew-"
TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)-modern")
SHA = re.compile(r"[0-9a-f]{40}")
STANZA = re.compile(
    r'(?m)^  url "https://github\.com/fantuz/DNSProxy\.git",\n'
    r'      tag: +"(?P<tag>[^"]+)",\n'
    r'      revision: +"(?P<sha>[^"]+)"\n'
)
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")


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


def git(*args, cwd=None, env=None):
    result = subprocess.run(
        ["git", *args], cwd=cwd, text=True, capture_output=True, check=False, env=env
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


def pin_text(text, tag, commit):
    match, old_tag, _ = pinned(text)
    if version(tag) < version(old_tag):
        raise PinError(f"The formula already pins {old_tag}, which is newer than {tag}")
    if not SHA.fullmatch(commit):
        raise PinError(f"{commit!r} is not a full commit hash")
    stanza = (
        'url "https://github.com/fantuz/DNSProxy.git",\n'
        f'      tag:      "{tag}",\n'
        f'      revision: "{commit}"\n'
    )
    return text[: match.start()] + "  " + stanza + text[match.end() :]


def pin(text, tag, remote=REMOTE):
    pinned(text)
    version(tag)
    commit, source_version = resolve(tag, remote)
    if source_version != dotted(tag):
        raise PinError(
            f"VERSION is {source_version!r} at {tag}, expected {dotted(tag)}"
        )
    return pin_text(text, tag, commit)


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


def newest_stable(tags):
    stable = [tag for tag in tags if TAG.fullmatch(tag)]
    if not stable:
        raise PinError("No published stable release such as v4.13.0-modern found")
    return max(stable, key=version)


def check_release(release, tag):
    """A release counts only once it is public and every asset is uploaded."""
    assets = release.get("assets") or []
    names = [asset.get("name") for asset in assets]
    if (
        release.get("tag_name") != tag
        or release.get("draft")
        or release.get("prerelease")
        or not release.get("published_at")
    ):
        raise PinError(f"{tag} is not a published stable release")
    if "SHA256SUMS" not in names or len(names) != len(set(names)):
        raise PinError(f"{tag} has no complete asset list with a SHA256SUMS manifest")
    if any(a.get("state") != "uploaded" or not a.get("size") for a in assets):
        raise PinError(f"{tag} still has assets that are not fully uploaded")


def gh_api(*args):
    result = subprocess.run(
        ["gh", "api", *args], text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise PinError(f"gh api failed: {result.stderr.strip()}")
    return result.stdout


def github_releases(repository=REPOSITORY):
    """Return the names of the published stable tags and a checker for one tag."""
    names = gh_api(
        "--paginate",
        f"repos/{repository}/releases?per_page=100",
        "--jq",
        ".[] | select(.draft == false and .prerelease == false) | .tag_name",
    ).split()

    def verify(tag):
        release = json.loads(gh_api(f"repos/{repository}/releases/tags/{tag}"))
        check_release(release, tag)

    return names, verify


def reconcile(work, tags, verify, remote=REMOTE, default="master", push=True):
    """Prepare the pin for the newest published release as a branch of `work`.

    Returns a dictionary with `changed`, `tag`, `commit` and, when a change is
    needed, `branch` and `candidate`. The default branch is only read.
    """
    git("check-ref-format", f"refs/heads/{default}")
    git("fetch", "--quiet", "--no-tags", "origin", f"refs/heads/{default}", cwd=work)
    base = git("rev-parse", "FETCH_HEAD", cwd=work)
    tag = newest_stable(tags)
    verify(tag)
    commit, source_version = resolve(tag, remote)
    if source_version != dotted(tag):
        raise PinError(
            f"VERSION is {source_version!r} at {tag}, expected {dotted(tag)}"
        )
    try:
        git("merge-base", "--is-ancestor", commit, base, cwd=work)
    except PinError:
        raise PinError(f"{tag} ({commit}) is not part of {default}") from None
    current = git("show", f"{base}:{FORMULA_PATH}", cwd=work) + "\n"
    target = pin_text(current, tag, commit)
    branch = f"{BRANCH_PREFIX}{tag}"
    ref = f"refs/heads/{branch}"
    existing = git("ls-remote", "--refs", "origin", ref, cwd=work).split()[:1]
    if target == current:
        # The pin is on the default branch, so its branch has done its job.
        if existing and push:
            git("push", "--quiet", "origin", "--delete", ref, cwd=work)
        return {"changed": False, "tag": tag, "commit": commit}
    git("checkout", "--quiet", "--detach", base, cwd=work)
    (Path(work) / FORMULA_PATH).write_text(target)
    git("add", "--", FORMULA_PATH, cwd=work)
    # The base's own date makes the same pin on the same base the same commit.
    date = git("show", "-s", "--format=%cI", base, cwd=work)
    env = {**os.environ, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
    identity = ["-c", f"user.name={BOT[0]}", "-c", f"user.email={BOT[1]}"]
    git(
        *identity,
        "commit",
        "--quiet",
        "--only",
        "-m",
        f"Pin Homebrew dnsp-modern to {tag}",
        "--",
        FORMULA_PATH,
        cwd=work,
        env=env,
    )
    candidate = git("rev-parse", "HEAD", cwd=work)
    if (
        git("show", "-s", "--format=%P", candidate, cwd=work) != base
        or git("diff", "--no-renames", "--name-only", base, candidate, cwd=work)
        != FORMULA_PATH
    ):
        raise PinError("The pin must be one formula-only commit on the default branch")
    if push and not (existing and existing[0] == candidate):
        # The branch belongs to this automation: a stale candidate is replaced.
        lease = f"--force-with-lease={ref}:{existing[0] if existing else ''}"
        git("push", "--quiet", lease, "origin", f"{candidate}:{ref}", cwd=work)
    return {
        "changed": True,
        "tag": tag,
        "commit": commit,
        "branch": branch,
        "candidate": candidate,
    }


def write_outputs(result, repository):
    lines = [
        f"{key}={str(value).lower() if isinstance(value, bool) else value}"
        for key, value in result.items()
    ]
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
            print("\n".join(lines), file=stream)
    tag = result["tag"]
    if result["changed"]:
        compare = (
            f"https://github.com/{repository}/compare/master...{result['branch']}"
            "?expand=1"
        )
        summary = (
            f"The formula should pin [{tag}](https://github.com/{repository}/releases/tag/{tag})"
            f" at `{result['commit']}`. [Open the pull request]({compare}): the "
            "`DNSProxy PR checks` result is required to merge it."
        )
    else:
        summary = f"The formula already pins {tag} at `{result['commit']}`."
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as stream:
            print(summary, file=stream)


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
    auto = commands.add_parser("reconcile")
    auto.add_argument("--repository", default=REPOSITORY)
    auto.add_argument("--default-branch", default="master")
    auto.add_argument("--no-push", action="store_true")
    auto.add_argument(
        "--tags-file",
        type=Path,
        help="Read release tag names from this file instead of asking GitHub",
    )
    options = parser.parse_args(argv)
    try:
        if options.command == "reconcile":
            if options.tags_file:
                tags, verify = options.tags_file.read_text().split(), lambda tag: None
            else:
                tags, verify = github_releases(options.repository)
            result = reconcile(
                Path.cwd(),
                tags,
                verify,
                options.remote,
                options.default_branch,
                not options.no_push,
            )
            write_outputs(result, options.repository)
            return 0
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
