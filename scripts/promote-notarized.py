#!/usr/bin/env python3
"""Check both macOS notarization receipts before replacing the CI archives."""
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


def check_build(archive, version, commit, arch):
    # Inspect the root record in place. Never unpack release files on the publisher.
    lines = None
    with tarfile.open(archive, 'r:gz') as package:
        for member in package:
            name = PurePosixPath(member.name)
            if name.is_absolute() or '..' in name.parts or not (member.isfile() or member.isdir()):
                raise ValueError(f'Unexpected member in {archive.name}')
            if name != PurePosixPath('BUILD-INFO.txt'):
                continue
            if lines is not None or not member.isfile() or not 0 < member.size <= 65536:
                raise ValueError(f'Invalid or duplicate BUILD-INFO.txt in {archive.name}')
            with package.extractfile(member) as record:
                lines = record.read().decode('utf-8').splitlines()
    if not lines:
        raise ValueError(f'Missing BUILD-INFO.txt in {archive.name}')
    for prefix, expected in [('DNSProxy ', version), ('Source commit: ', commit),
                             ('Architecture: ', arch), ('Signing: ', SIGNING)]:
        if [line for line in lines if line.startswith(prefix)] != [prefix + expected]:
            raise ValueError(f'Wrong or duplicate {prefix.strip()} in {archive.name}')


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError('Duplicate field in notarization receipt')
    return fields


def check_receipt(receipt, archive, version, commit, arch):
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
    if data != {'id': data['id'], 'status': 'Accepted', 'commit': commit, 'arch': arch, 'sha256': digest}:
        raise ValueError(f'Expected Apple acceptance for this exact build in {receipt.name}')
    check_build(archive, version, commit, arch)
    return submission


def promote(signed, assets, commit):
    version = (ROOT / 'VERSION').read_text(encoding='ascii').strip()
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version) or not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Expected a release version and full commit SHA')
    archives = {arch: f'dnsp-modern-{version}-macos-{arch}.tar.gz' for arch in ('x86_64', 'arm64')}
    payload = {name + suffix for name in archives.values() for suffix in ('', '.sha256')}
    expected = payload | {f'notarization-{arch}.json' for arch in archives}
    if {p.name for p in signed.iterdir()} != expected:
        raise ValueError('Expected exactly two signed Mac archives, their checksums and both receipts')
    for folder, names in ((signed, expected), (assets, payload)):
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
        for arch, name in archives.items():
            receipt = signed / f'notarization-{arch}.json'
            submission = check_receipt(receipt, stage / name, version, commit, arch)
            if submission in ids:
                raise ValueError('Duplicate Apple submission ID across architectures')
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
    print(f'Verified and promoted notarized Intel and Apple Silicon archives for {args.commit}.')


if __name__ == '__main__':
    main()
