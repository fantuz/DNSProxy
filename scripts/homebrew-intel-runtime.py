#!/usr/bin/env python3
"""Install the optional GTK desktop runtime on an Intel Mac from a frozen Homebrew graph.

Current Homebrew no longer publishes Intel bottles for GTK 4 and PyGObject, so
`brew install gtk4 pygobject3` compiles dozens of formulae and outlives a CI job.
This script freezes the last verified bottle graph instead: homebrew-core is
checked out at one immutable commit, both formulae must match an exact version
and Sonoma bottle checksum, and installation is forced to use bottles and then
confirmed to have poured them. Nothing here claims that current Homebrew still
supports Intel Macs. Apple Silicon keeps using the current `brew install`.

Adapted from the entropy-service macOS qualification (MIT).
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CORE_SHA = "4851c1f19466880a685aafb3241e4b20328a0c72"
BOTTLE_TAG = "sonoma"
# formula -> (exact version, sha256 of its Sonoma bottle at CORE_SHA)
FORMULAE = {
    "gtk4": ("4.22.4", "feac21bdf3f9625e7ee42e7e2398ad4c07a37c0b3d976aab6365ad4c0d5aaf17"),
    "pygobject3": ("3.56.3", "fe7694cb7e11b373bd8f20f7268a9123a87f46b2534b2a1693aa63fbefd65008"),
}
ATTEMPTS = 3


class RuntimeMismatch(Exception):
    """The frozen graph is not what was installed or what the tap offers."""


def run_command(argv):
    # An automatic update would move homebrew-core off the pinned commit.
    env = dict(os.environ, HOMEBREW_NO_INSTALL_FROM_API="1", HOMEBREW_NO_AUTO_UPDATE="1")
    return subprocess.run(argv, check=True, text=True, stdout=subprocess.PIPE, env=env).stdout


def retry(operation, *, sleep=time.sleep):
    """Retry an idempotent network step: three attempts, 5 s then 10 s apart."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return operation()
        except subprocess.CalledProcessError:
            if attempt == ATTEMPTS:
                raise
            delay = attempt * 5
            print(f"Network operation failed; retry {attempt + 1}/{ATTEMPTS} in {delay}s", file=sys.stderr)
            sleep(delay)


def pin_core(runner=run_command, *, sleep=time.sleep):
    retry(lambda: runner(["brew", "tap", "--force", "homebrew/core"]), sleep=sleep)
    core = runner(["brew", "--repository", "homebrew/core"]).strip()
    retry(lambda: runner(["git", "-C", core, "fetch", "--no-tags", "--depth=1", "origin", CORE_SHA]), sleep=sleep)
    runner(["git", "-C", core, "checkout", "--detach", CORE_SHA])
    head = runner(["git", "-C", core, "rev-parse", "HEAD"]).strip()
    if head != CORE_SHA:
        raise RuntimeMismatch(f"homebrew-core is at {head}, not the pinned {CORE_SHA}")
    print(runner(["git", "-C", core, "show", "-s", "--format=%H %cI %s"]).strip())
    return core


def offered_problems(name, formula):
    """Differences between the tapped formula and the frozen version and bottle."""
    version, sha256 = FORMULAE[name]
    problems = []
    if formula.get("versions", {}).get("stable") != version:
        problems.append(f"{name} is {formula.get('versions', {}).get('stable')}, expected {version}")
    bottle = formula.get("bottle", {}).get("stable", {}).get("files", {}).get(BOTTLE_TAG, {})
    if bottle.get("sha256") != sha256:
        problems.append(f"{name} {BOTTLE_TAG} bottle is {bottle.get('sha256')}, expected {sha256}")
    return problems


def installed_problems(formulae):
    """Both formulae must be present and every one poured from a bottle."""
    by_name = {formula.get("name"): formula for formula in formulae}
    problems = [f"{name} is not installed" for name in FORMULAE if name not in by_name]
    for name, formula in by_name.items():
        if not any(keg.get("poured_from_bottle") is True for keg in formula.get("installed", [])):
            problems.append(f"{name} was not poured from a bottle")
    return problems


def install(runner=run_command, *, sleep=time.sleep):
    pin_core(runner, sleep=sleep)
    problems = []
    for name in FORMULAE:
        info = json.loads(runner(["brew", "info", "--json=v2", f"homebrew/core/{name}"]))
        problems += offered_problems(name, info["formulae"][0])
    if problems:
        raise RuntimeMismatch("; ".join(problems))
    runner(["brew", "install", "--formula", "--force-bottle"] + [f"homebrew/core/{name}" for name in FORMULAE])
    for name, (version, _) in FORMULAE.items():
        listed = runner(["brew", "list", "--versions", name]).strip()
        if listed != f"{name} {version}":
            raise RuntimeMismatch(f"brew lists '{listed}', expected '{name} {version}'")
    info = json.loads(runner(["brew", "info", "--json=v2", "--formula"] + list(FORMULAE)))
    problems = installed_problems(info["formulae"])
    if problems:
        raise RuntimeMismatch("; ".join(problems))


def main(argv=None, runner=run_command):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["install"])
    parser.add_argument("--record", type=Path, help="write the pin and `brew list --versions` here")
    parser.add_argument("--github-env", action="store_true",
                        help="export HOMEBREW_NO_INSTALL_FROM_API=1 to later workflow steps")
    args = parser.parse_args(argv)
    if args.github_env:
        with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as env_file:
            env_file.write("HOMEBREW_NO_INSTALL_FROM_API=1\n")
    try:
        install(runner)
    except (RuntimeMismatch, subprocess.CalledProcessError, KeyError, IndexError, json.JSONDecodeError) as error:
        print(f"::error::Intel Homebrew desktop runtime: {error}", file=sys.stderr)
        return 1
    if args.record:
        args.record.parent.mkdir(parents=True, exist_ok=True)
        args.record.write_text(f"homebrew-core {CORE_SHA}\n" + runner(["brew", "list", "--versions"]), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
