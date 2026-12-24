#!/usr/bin/env python3
"""Require Apple acceptance for both macOS archives and both disk images."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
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


def check_build(archive, version, commit, arch):
    # Inspect in place. Never extract or run release files on the publisher.
    native = tuple(map(int, version.split('.'))) >= (4, 16, 0)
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
    packages = {arch: f'dnsp-modern-{version}-macos-{arch}' for arch in ('x86_64', 'arm64')}
    originals = {name + ext for name in packages.values() for ext in ('.tar.gz', '.tar.gz.sha256')}
    images = {name + ext for name in packages.values() for ext in ('.dmg', '.dmg.sha256')}
    payload = originals | images
    expected = payload | {f'notarization-{arch}{kind}.json' for arch in packages for kind in ('', '-dmg')}
    if {p.name for p in signed.iterdir()} != expected:
        raise ValueError('Expected two signed Mac archives, two images, four checksums and four receipts')
    if any(p.name.endswith(('.dmg', '.dmg.sha256')) for p in assets.iterdir()):
        raise ValueError('Only the protected signing job may supply disk images')
    for folder, names in ((signed, expected), (assets, originals)):
        for name in names:
            path = folder / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(f'Expected a regular file: {path}')

    # Validate the staged bytes that will actually be renamed. A failed check
    # on either architecture leaves both original packages and sidecars intact.
    with tempfile.TemporaryDirectory(dir=assets) as directory:
        stage = Path(directory)
        for name in payload:
            shutil.copyfile(signed / name, stage / name)
        ids = set()
        for arch, name in packages.items():
            archive = stage / (name + '.tar.gz')
            app_id, digest = check_receipt(signed / f'notarization-{arch}.json', archive, commit, arch)
            check_build(archive, version, commit, arch)
            image_id, _ = check_receipt(signed / f'notarization-{arch}-dmg.json',
                                        stage / (name + '.dmg'), commit, arch, digest)
            for submission in (app_id, image_id):
                if submission in ids:
                    raise ValueError('Duplicate Apple submission ID')
                ids.add(submission)
        for name in payload:
            (stage / name).replace(assets / name)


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
    print(f'Verified and promoted notarized Intel and Apple Silicon archives and images for {args.commit}.')


if __name__ == '__main__':
    main()
