"""Build and validate versioned download links without changing the release assets."""
import argparse
import json
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit


START = "<!-- dnsp-downloads:start -->"
END = "<!-- dnsp-downloads:end -->"
PLACEHOLDER = "<!-- dnsp-downloads -->"
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
# GitHub's combined releases view can append "..." after 9,997 Markdown characters.
PREVIEW_LIMIT = 9_997
ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"(?<=\]\()[^)\s]+(?=\))")


def downloads(version, repository, *, macos=True, windows_arm64=True, gui=True,
              windows_installer=True, windows_gui=True, universal=None):
    if not re.fullmatch(VERSION, version):
        raise ValueError("Expected a MAJOR.MINOR.PATCH release version")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("Expected an owner/repository name")
    root = f"https://github.com/{repository}"
    tag = f"v{version}-modern"
    docs = f"{root}/blob/{tag}"
    assets = set()

    def asset(label, name):
        assets.add(name)
        return f"[{label}]({root}/releases/download/{tag}/{quote(name, safe='')})"

    lines = [START, "## Downloads", ""]

    def row(*cells):
        lines.append("| " + " | ".join(cells) + " |")

    def windows(label, suffix, arm=True):
        return [asset(label, f"dnsp-modern-{version}-windows-amd64-{suffix}"),
                asset(label, f"dnsp-modern-{version}-windows-arm64-{suffix}") if arm else "Not available"]

    intro = []
    if windows_gui:
        intro.append("For a Windows desktop install, choose **Desktop Setup**. It includes the resolver, "
                     "monitor and private GTK and Python runtime.")
    if windows_installer:
        intro.append("For a service without the monitor, use **Resolver Setup**.")
    intro.append("The ZIP runs from an extracted folder.")
    lines.extend([" ".join(intro), ""])
    row("Windows package", "x64", "Windows 11 ARM64")
    row("---", "---", "---")
    if windows_gui:
        row("Resolver and monitor", *windows("Desktop Setup", "gui-setup.exe"))
    if windows_installer:
        row("Resolver and optional service", *windows("Resolver Setup", "setup.exe"))
    row("Portable command line", *windows("ZIP", "poc.zip", windows_arm64))
    lines.extend(["", "For the ZIP, extract the entire folder and run **Start-DNSProxy.cmd**. "
                  "Keep the EXE, DLLs and certificate bundle together. "
                  f"[Windows setup and verification]({docs}/docs/WINDOWS.md#download-and-start)", ""])
    if macos:
        numbers = tuple(map(int, version.split(".")))
        native = numbers >= (4, 16, 0)
        # From 4.16.0 one universal archive and disk image serve every Mac.
        # Historical refreshes use the actual asset list and must never invent a link.
        if universal is None:
            universal = native
        if universal:
            row("macOS 15 or later", "Apple Silicon and Intel")
            row("---", "---")
            for label, kind, ext in (("Desktop monitor", "DMG", "dmg"),
                                     ("Full archive with CLI and service helper", "TAR.GZ", "tar.gz")):
                row(label, asset(kind, f"dnsp-modern-{version}-macos-universal.{ext}"))
            lines.extend(["", "The same download runs natively on Apple Silicon and Intel Macs. "
                          "Verify the DMG, open it and drag **DNSProxy.app** to **Applications**. "
                          "Eject the image before launching the app. The full archive includes the "
                          "same signed and notarized app, the CLI and the service helper.", ""])
        else:
            links = [asset(label, f"dnsp-modern-{version}-macos-{arch}.tar.gz")
                     for label, arch in (("Apple Silicon TAR.GZ", "arm64"), ("Intel TAR.GZ", "x86_64"))]
            lines.extend(["**macOS 15 or later** · " + " · ".join(links), ""])
        if native:
            monitor = ("Open **DNSProxy.app** for the native monitor without Homebrew. "
                       f"The [advanced controls]({docs}/docs/MACOS-GUI.md) are native too. ")
        else:
            # Keep the original launcher and GTK instructions for historical downloads.
            launcher = "DNSProxy.app" if numbers >= (4, 15, 1) else "Start-DNSProxy-GUI.command"
            monitor = ("For the monitor, install the runtime with `brew install gtk4 pygobject3` and open "
                       f"**{launcher}**. " if windows_gui else "")
        lines.extend(["Verify the archive before extracting it. **Start-DNSProxy.command** starts the "
                      f"resolver on local port 5053. {monitor}The [macOS guide]({docs}/docs/MACOS.md"
                      "#download-and-start) covers verification, first launch and system DNS.", ""])

    if gui:
        lines.extend(["**Linux** users can install the resolver for their CPU and add the optional "
                      "monitor for the same distribution. Each monitor package works on both architectures.", ""])
    headers = ["Distribution", "x86-64 resolver", "ARM64 resolver"]
    if gui:
        headers.append("Optional monitor")
    row(*headers)
    row(*["---"] * len(headers))
    for label, distro in (("Ubuntu 22.04", "ubuntu22.04"), ("Ubuntu 24.04", "ubuntu24.04"), ("Debian 13", "debian13")):
        links = [asset("DEB", f"dnsp-modern_{version}+{distro}_{arch}.deb") for arch in ("amd64", "arm64")]
        if gui:
            links.append(asset("GUI DEB", f"dnsp-modern-gui_{version}+{distro}_all.deb"))
        row(label, *links)
    links = [asset("RPM", f"dnsp-modern-{version}-1.el9.{arch}.rpm") for arch in ("x86_64", "aarch64")]
    if gui:
        links.append(asset("GUI RPM", f"dnsp-modern-gui-{version}-1.el9.noarch.rpm"))
    row("Rocky Linux 9", *links)
    guides = f"[Linux packages and architectures]({docs}/packaging/README-packaging.md#packages-and-architectures)"
    if windows_gui:
        guides += f" · [Desktop monitor setup]({docs}/docs/DESKTOP-GUI.md)"
    lines.extend(["", guides, "", "### Verify the download", "",
                  f"Save {asset('SHA256SUMS', 'SHA256SUMS')} beside the original file. Compare its entry for the "
                  "**exact filename** with the SHA-256 of the file you downloaded. Replace `FILE` with that filename.", ""])
    row("System", "Command")
    row("---", "---")
    row("Windows PowerShell", r"`Get-FileHash -Algorithm SHA256 .\FILE`")
    if macos:
        row("macOS", "`shasum -a 256 FILE`")
    row("Linux", "`sha256sum FILE`")
    if windows_gui:
        sources = [asset(label, f"dnsp-modern-{version}-windows-{arch}-gui-sources.zip")
                   for label, arch in (("x64", "amd64"), ("ARM64", "arm64"))]
        lines.extend(["", "For redistribution, the Windows desktop runtime sources are available for "
                      + " and ".join(sources) + ". Installation needs only the matching setup file."])
    lines.extend(["", END])
    return "\n".join(lines), assets


def check_file(root, path, fragment):
    target = (root / unquote(path)).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError(f"Unknown release guide: {path}")
    if fragment:
        # Release guides use unique, plain Markdown headings.
        names = [re.sub(r"[^\w -]", "", line.lstrip("#").strip().lower()).replace(" ", "-")
                 for line in target.read_text(encoding="utf-8").splitlines() if line.startswith("#")]
        if unquote(fragment) not in names:
            raise ValueError(f"Unknown release heading: {path}#{fragment}")


def validate(notes, repository, tag, available, *, root=None, previous_tag=None):
    """Check final Markdown, including any links outside the generated table."""
    if END not in notes[:PREVIEW_LIMIT]:
        raise ValueError("Downloads would be clipped on GitHub’s releases page. Move the table earlier "
                         "or shorten it to fit within the first 9,997 characters.")
    project = f"https://github.com/{repository}"
    expected = {f"{project}/releases/download/{tag}/{quote(name, safe='')}" for name in available}
    # Include bare download URLs in release prose as well as Markdown links.
    linked = set(re.findall(r"https?://[^\s()<>`]+/releases/(?:latest/)?download/[^\s()<>`]+", notes))
    if linked - expected:
        raise ValueError("Wrong release download: " + ", ".join(sorted(linked - expected)))
    if expected - linked:
        raise ValueError("Unlinked release assets: " + ", ".join(sorted(expected - linked)))
    for url in LINK.findall(notes):
        if not url.startswith(("https://", "http://")):
            raise ValueError(f"Unresolved release link: {url}")
        if root and url.startswith(f"{project}/blob/{tag}/"):
            parts = urlsplit(url)
            check_file(root, parts.path.split(f"/blob/{tag}/", 1)[1], parts.fragment)
        if previous_tag and url.startswith(f"{project}/compare/") and url != f"{project}/compare/{previous_tag}...{tag}":
            raise ValueError(f"Wrong release comparison: {url}")


def render(version, repository, assets=None, previous_tag=None, root=ROOT):
    joined = True if assets and any("-macos-universal." in name for name in assets) else None
    block, expected = downloads(version, repository, universal=joined)
    tag = f"v{version}-modern"
    source = root / "docs" / "releases" / f"{version}.md"
    content = source.read_text(encoding="utf-8").strip() if source.is_file() else ""

    def pin(match):
        url = match.group()
        if url.startswith(("https://", "http://")):
            return url
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or parts.query or not parts.path:
            raise ValueError(f"Invalid release link: {url}")
        path = (source.parent / unquote(parts.path)).resolve().relative_to(root).as_posix()
        suffix = f"#{parts.fragment}" if parts.fragment else ""
        return f"https://github.com/{repository}/blob/{tag}/{quote(path)}{suffix}"

    content = LINK.sub(pin, content)
    if START in content or END in content or content.count(PLACEHOLDER) > 1:
        raise ValueError("Expected at most one release download placeholder")
    # Prefer the author's placement. For a long introduction keep the whole
    # block visible in the combined releases view, without truncating prose.
    if PLACEHOLDER in content and content.index(PLACEHOLDER) + len(block) <= PREVIEW_LIMIT:
        notes = content.replace(PLACEHOLDER, block)
    else:
        notes = (block + "\n\n" + content.replace(PLACEHOLDER, "").strip()).rstrip()
    if content and previous_tag and f"https://github.com/{repository}/compare/" not in notes:
        notes += f"\n\n[Full comparison](https://github.com/{repository}/compare/{previous_tag}...{tag})"
    validate(notes, repository, tag, expected if assets is None else set(assets), root=root, previous_tag=previous_tag)
    return notes


def refresh(release, repository):
    match = re.fullmatch(f"v({VERSION})-modern", release["tag_name"])
    if not match or release.get("draft") or release.get("prerelease"):
        raise ValueError("Expected a published stable DNSProxy modern release")
    available = {asset["name"] for asset in release["assets"]
                 if asset.get("state", "uploaded") == "uploaded" and asset.get("size", 1) > 0}
    # Older releases have no macOS packages. Never add broken links to them;
    # if either architecture is present, require the complete pair. A universal
    # release needs both its archive and its disk image.
    universal = any("-macos-universal." in asset["name"] for asset in release["assets"])
    macos = universal or any(name.endswith(("-macos-x86_64.tar.gz", "-macos-arm64.tar.gz")) for name in available)
    windows_arm64 = any(name.endswith('-windows-arm64-poc.zip') for name in available)
    gui = any(name.startswith(("dnsp-modern-gui_", "dnsp-modern-gui-")) for name in available)
    windows_installer = any(name.endswith(('-windows-amd64-setup.exe', '-windows-arm64-setup.exe')) for name in available)
    windows_gui = any(name.endswith(('-gui-setup.exe', '-gui-sources.zip')) for name in available)
    block, expected = downloads(match.group(1), repository, macos=macos, windows_arm64=windows_arm64,
                                gui=gui, windows_installer=windows_installer, windows_gui=windows_gui,
                                universal=universal)
    missing = expected - available
    if missing:
        raise ValueError("Release is missing downloads: " + ", ".join(sorted(missing)))
    body = release.get("body") or ""
    if START in body or END in body:
        if body.count(START) != 1 or body.count(END) != 1 or body.index(START) > body.index(END):
            raise ValueError("Release has malformed download table markers")
        before, rest = body.split(START, 1)
        _, after = rest.split(END, 1)
        notes = before + block + after
    else:
        notes = block + "\n\n" + body.lstrip()
    validate(notes, repository, release["tag_name"], available)
    return notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", nargs="?")
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", "fantuz/DNSProxy"))
    parser.add_argument("--release-json", type=Path, help="GitHub REST release response to refresh")
    parser.add_argument("--assets", nargs="+", help="Verified filenames, including SHA256SUMS")
    parser.add_argument("--previous-tag", help="Previous published stable tag")
    args = parser.parse_args()
    if bool(args.version) == bool(args.release_json):
        parser.error("Provide either a version or --release-json")
    try:
        if args.release_json:
            notes = refresh(json.loads(args.release_json.read_text(encoding="utf-8")), args.repository)
        else:
            notes = render(args.version, args.repository, args.assets, args.previous_tag)
    except (ValueError, KeyError) as error:
        parser.error(str(error))
    print(notes.rstrip())


if __name__ == "__main__":
    main()
