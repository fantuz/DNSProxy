#!/usr/bin/env python3
"""Require Apple acceptance for the universal macOS archive and its disk image."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import struct
import sys
import tarfile
import tempfile
from uuid import UUID


ROOT = Path(__file__).resolve().parents[1]
SIGNING = ('Developer ID Application signed. Apple notarization accepted. '
           'DNSProxy.app has a stapled ticket.')
APP = 'DNSProxy.app/Contents'
EXECUTABLES = {'dnsp-modern', 'dnsp-macos', f'{APP}/MacOS/DNSProxy', f'{APP}/Helpers/dnsp-modern'}
NATIVE_FILES = EXECUTABLES | {f'{APP}/Info.plist', f'{APP}/Resources/MACOS-GUI.md'}
NATIVE_DIRS = {str(parent).casefold() for path in NATIVE_FILES for parent in PurePosixPath(path).parents}
GTK_PATHS = ('gui', f'{APP}/Resources/gui'.casefold(), 'update-blocklist.py')
THIN = ('x86_64', 'arm64')
# Mach-O CPU types for the two supported Macs: CPU_TYPE_X86_64 and CPU_TYPE_ARM64.
SLICES = {0x01000007: 'x86_64', 0x0100000c: 'arm64'}
MAX_EXECUTABLE = 64 << 20


def check_universal(name, data):
    """Read the fat header in place. A release executable holds exactly one
    64-bit slice for each supported Mac, inside the file and not overlapping."""
    if len(data) < 8 or struct.unpack('>II', data[:8]) != (0xcafebabe, len(SLICES)):
        raise ValueError(f'Expected a universal executable with two slices: {name}')
    found, ranges = set(), []
    for index in range(len(SLICES)):
        entry = data[8 + 20 * index:28 + 20 * index]
        if len(entry) != 20:
            raise ValueError(f'Truncated universal header: {name}')
        cpu, _, offset, size, _ = struct.unpack('>IIIII', entry)
        if cpu not in SLICES or SLICES[cpu] in found:
            raise ValueError(f'Unexpected or repeated architecture in {name}')
        found.add(SLICES[cpu])
        # Every slice is a little-endian 64-bit Mach-O image past the header.
        if offset < 48 or not size or offset + size > len(data) or data[offset:offset + 4] != b'\xcf\xfa\xed\xfe':
            raise ValueError(f'Invalid {SLICES[cpu]} slice in {name}')
        ranges.append((offset, offset + size))
    ranges.sort()
    if ranges[0][1] > ranges[1][0]:
        raise ValueError(f'Overlapping slices in {name}')


def check_build(archive, version, commit, arch):
    # Inspect in place. Never extract or run release files on the publisher.
    native = tuple(map(int, version.split('.'))) >= (4, 16, 0)
    universal = arch == 'universal'
    missing = NATIVE_FILES.copy() if native else set()
    seen = set()
    lines = None
    with tarfile.open(archive, 'r:gz') as package:
        for member in package:
            name = PurePosixPath(member.name)
            if name.is_absolute() or '..' in name.parts or not (member.isfile() or member.isdir()):
                raise ValueError(f'Unexpected member in {archive.name}')
            if native:
                # Account for ./ prefixes and case-insensitive Mac volumes.
                path = name.as_posix()
                key = path.casefold()
                if key in seen:
                    raise ValueError(f'Duplicate member in {archive.name}')
                seen.add(key)
                if key in NATIVE_DIRS and not member.isdir():
                    raise ValueError(f'Expected a directory at {name} in {archive.name}')
                if any(key == old or key.startswith(old + '/') for old in GTK_PATHS):
                    raise ValueError(f'Legacy desktop files in {archive.name}')
                if path in missing:
                    if not member.isfile() or not member.size:
                        raise ValueError(f'Invalid {name} in {archive.name}')
                    if path in EXECUTABLES and member.mode != 0o755:
                        raise ValueError(f'Expected 0755 for {name} in {archive.name}')
                    if path in EXECUTABLES and universal:
                        if member.size > MAX_EXECUTABLE:
                            raise ValueError(f'Unexpected size for {name} in {archive.name}')
                        with package.extractfile(member) as code:
                            check_universal(f'{name} in {archive.name}', code.read())
                    missing.remove(path)
            if name != PurePosixPath('BUILD-INFO.txt'):
                continue
            if lines is not None or not member.isfile() or not 0 < member.size <= 65536:
                raise ValueError(f'Invalid or duplicate BUILD-INFO.txt in {archive.name}')
            with package.extractfile(member) as record:
                lines = record.read().decode('utf-8').splitlines()
    if not lines:
        raise ValueError(f'Missing BUILD-INFO.txt in {archive.name}')
    if missing:
        raise ValueError(f'Missing native files in {archive.name}: {", ".join(sorted(missing))}')
    fields = [('DNSProxy ', version), ('Source commit: ', commit),
              ('Architecture: ', arch), ('Signing: ', SIGNING)]
    if universal:
        fields.append(('Slices: ', ' '.join(THIN)))
    if native:
        if any(line.startswith('Optional GUI:') for line in lines):
            raise ValueError(f'Legacy desktop marker in {archive.name}')
        fields.extend([('Compilation profile: ', 'release'),
                       ('Finder monitor: ', 'native SwiftUI and Charts, no Homebrew required')])
    for prefix, expected in fields:
        if [line for line in lines if line.startswith(prefix)] != [prefix + expected]:
            raise ValueError(f'Wrong or duplicate {prefix.strip()} in {archive.name}')


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError('Duplicate field in notarization receipt')
    return fields


def check_receipt(receipt, archive, commit, arch, archive_digest=None):
    if not archive.stat().st_size:
        raise ValueError(f'Empty signed package: {archive.name}')
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = archive.with_name(archive.name + '.sha256')
    if sidecar.read_bytes() != f'{digest}  {archive.name}\n'.encode('ascii'):
        raise ValueError(f'Wrong checksum or filename in {sidecar.name}')
    data = json.loads(receipt.read_bytes(), object_pairs_hook=unique_fields)
    if not isinstance(data, dict) or not isinstance(data.get('id'), str):
        raise ValueError(f'Missing submission ID in {receipt.name}')
    submission = UUID(data['id'])
    if not submission.int or str(submission) != data['id'].lower():
        raise ValueError(f'Invalid submission ID in {receipt.name}')
    expected = {'id': data['id'], 'status': 'Accepted', 'commit': commit, 'arch': arch, 'sha256': digest}
    if archive_digest is not None:
        expected['archive_sha256'] = archive_digest
    if data != expected:
        raise ValueError(f'Expected Apple acceptance for this exact build in {receipt.name}')
    return submission, digest


def promote(signed, assets, commit):
    version = (ROOT / 'VERSION').read_text(encoding='ascii').strip()
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version) or not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Expected a release version and full commit SHA')
    name = f'dnsp-modern-{version}-macos-universal'
    # The native jobs upload one tested package for each architecture. The
    # protected signing job joins them, so they leave the release set here.
    superseded = {f'dnsp-modern-{version}-macos-{arch}{ext}' for arch in THIN for ext in ('.tar.gz', '.tar.gz.sha256')}
    payload = {name + ext for ext in ('.tar.gz', '.tar.gz.sha256', '.dmg', '.dmg.sha256')}
    expected = payload | {'notarization-universal.json', 'notarization-universal-dmg.json'}
    if {p.name for p in signed.iterdir()} != expected:
        raise ValueError('Expected one signed universal Mac archive, one image, two checksums and two receipts')
    if any(p.name.endswith(('.dmg', '.dmg.sha256')) or '-macos-universal' in p.name for p in assets.iterdir()):
        raise ValueError('Only the protected signing job may supply the universal package and disk image')
    for folder, names in ((signed, expected), (assets, superseded)):
        for item in names:
            path = folder / item
            if path.is_symlink() or not path.is_file():
                raise ValueError(f'Expected a regular file: {path}')

    # Validate the staged bytes that will actually be renamed. A failed check
    # leaves both tested packages and their sidecars intact.
    with tempfile.TemporaryDirectory(dir=assets) as directory:
        stage = Path(directory)
        for item in payload:
            shutil.copyfile(signed / item, stage / item)
        archive = stage / (name + '.tar.gz')
        app_id, digest = check_receipt(signed / 'notarization-universal.json', archive, commit, 'universal')
        check_build(archive, version, commit, 'universal')
        image_id, _ = check_receipt(signed / 'notarization-universal-dmg.json',
                                    stage / (name + '.dmg'), commit, 'universal', digest)
        if app_id == image_id:
            raise ValueError('Duplicate Apple submission ID')
        for item in payload:
            (stage / item).replace(assets / item)
        for item in superseded:
            (assets / item).unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('signed', type=Path)
    parser.add_argument('assets', type=Path)
    parser.add_argument('commit')
    args = parser.parse_args()
    try:
        promote(args.signed, args.assets, args.commit)
    except (ValueError, OSError, EOFError, tarfile.TarError) as error:
        sys.exit(str(error))
    print(f'Verified and promoted the notarized universal Mac archive and image for {args.commit}.')


if __name__ == '__main__':
    main()
