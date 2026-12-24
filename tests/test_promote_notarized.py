"""Offline fixtures for the macOS release promotion gate."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/promote-notarized.py'
spec = importlib.util.spec_from_file_location('promotion', SCRIPT)
promotion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(promotion)
VERSION = (ROOT / 'VERSION').read_text().strip()
COMMIT = 'a' * 40
IDS = {'x86_64': 'f8911204-ad35-43ce-a2f4-80a3d46d5abc', 'arm64': 'f40d30ea-76c0-4acb-b830-c373d10b6820'}
IMAGE_IDS = {'x86_64': 'ae01817b-7d06-49fd-b6a0-1da512db98c9', 'arm64': '0819dd23-64ce-4402-9348-fc36d5fbf8ac'}


def snapshot(folder):
    return {p.name: p.read_bytes() for p in folder.iterdir()}


class PromotionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.signed = self.root / 'signed'
        self.assets = self.root / 'release-assets'
        self.assets.mkdir()
        self.signed.mkdir()
        for arch in IDS:
            self.package(arch)
        for name in snapshot(self.signed):
            if name.endswith(('.tar.gz', '.tar.gz.sha256')):
                (self.assets / name).write_bytes(b'original ' + name.encode())
        (self.assets / 'other.deb').write_bytes(b'unaffected')

    def package(self, arch, change=None, members=('./BUILD-INFO.txt',)):
        # Regenerate both hashes after a deliberate metadata change so the
        # archive check, rather than a stale sidecar, must catch it.
        info = (f'DNSProxy {VERSION}\nSource commit: {COMMIT}\nArchitecture: {arch}\n'
                'Compilation profile: release\nSigning: Developer ID Application signed. '
                'Apple notarization accepted. DNSProxy.app has a stapled ticket.\n')
        if change:
            info = info.replace(*change)
        archive = self.signed / f'dnsp-modern-{VERSION}-macos-{arch}.tar.gz'
        with tarfile.open(archive, 'w:gz') as package:
            for name in members:
                item = tarfile.TarInfo(name)
                item.size = len(info.encode())
                package.addfile(item, io.BytesIO(info.encode()))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        sidecar = self.signed / (archive.name + '.sha256')
        sidecar.write_bytes(f'{digest}  {archive.name}\n'.encode())
        receipt = self.signed / f'notarization-{arch}.json'
        receipt.write_text(json.dumps({'id': IDS[arch], 'status': 'Accepted', 'commit': COMMIT,
                                       'arch': arch, 'sha256': digest}))
        image = self.signed / f'dnsp-modern-{VERSION}-macos-{arch}.dmg'
        image.write_bytes(b'stapled disk image for ' + arch.encode())
        image_hash = hashlib.sha256(image.read_bytes()).hexdigest()
        (self.signed / (image.name + '.sha256')).write_bytes(f'{image_hash}  {image.name}\n'.encode())
        (self.signed / f'notarization-{arch}-dmg.json').write_text(json.dumps({
            'id': IMAGE_IDS[arch], 'status': 'Accepted', 'commit': COMMIT, 'arch': arch,
            'sha256': image_hash, 'archive_sha256': digest,
        }))
        return archive, sidecar, receipt

    def reject(self, commit=COMMIT):
        before = snapshot(self.assets)
        with self.assertRaises((ValueError, tarfile.TarError)):
            promotion.promote(self.signed, self.assets, commit)
        self.assertEqual(snapshot(self.assets), before)

    def test_cli_replaces_archives_and_adds_both_images_with_sidecars(self):
        signed = snapshot(self.signed)
        expected = snapshot(self.assets)
        expected.update((name, data) for name, data in signed.items() if not name.endswith('.json'))
        subprocess.run([sys.executable, str(SCRIPT), 'signed', 'release-assets', COMMIT],
                       cwd=self.root, check=True, capture_output=True)
        self.assertEqual(snapshot(self.assets), expected)
        self.assertEqual(snapshot(self.signed), signed)
        self.assertEqual(set(self.root.iterdir()), {self.assets, self.signed})

    def test_image_bound_to_exact_archive_and_distinct_acceptance(self):
        receipt = self.signed / 'notarization-arm64-dmg.json'
        data = json.loads(receipt.read_bytes())
        for key, value in [('id', IDS['arm64']), ('id', IMAGE_IDS['x86_64']), ('status', 'In Progress'),
                           ('commit', 'b' * 40), ('sha256', 'c' * 64), ('archive_sha256', 'd' * 64),
                           ('arch', 'x86_64')]:
            with self.subTest(key=key, value=value):
                receipt.write_text(json.dumps({**data, key: value}))
                self.reject()
        receipt.write_text(json.dumps({k: v for k, v in data.items() if k != 'archive_sha256'}))
        self.reject()

    def test_tampered_or_untrusted_disk_image(self):
        image = self.signed / f'dnsp-modern-{VERSION}-macos-arm64.dmg'
        (self.assets / image.name).write_bytes(b'from untrusted CI')
        self.reject()
        (self.assets / image.name).unlink()
        image.write_bytes(b'changed after signing')
        self.reject()
        (self.signed / (image.name + '.sha256')).write_bytes(
            f'{hashlib.sha256(image.read_bytes()).hexdigest()}  {image.name}\n'.encode())
        self.reject()

    def test_wrong_or_duplicate_submission_leaves_both_packages_untouched(self):
        receipt = self.signed / 'notarization-arm64.json'
        data = json.loads(receipt.read_bytes())
        for field, value in [('status', 'Invalid'), ('id', IDS['x86_64'].upper()), ('id', 'not-a-uuid'),
                             ('arch', 'x86_64'), ('commit', 'b' * 40), ('sha256', '0' * 64)]:
            with self.subTest(field=field, value=value):
                receipt.write_text(json.dumps({**data, field: value}))
                self.reject()
        for field in data:
            with self.subTest(missing=field):
                receipt.write_text(json.dumps({k: v for k, v in data.items() if k != field}))
                self.reject()
        receipt.write_text('{"status":"Invalid",' + json.dumps(data)[1:])
        self.reject()

    def test_changed_package_or_mislabeled_checksum(self):
        archive, sidecar, _ = self.package('arm64')
        checksum = sidecar.read_bytes()
        for bad in (checksum.replace(b'arm64', b'x86_64'), checksum * 2, b'0' * 64 + checksum[64:]):
            sidecar.write_bytes(bad)
            self.reject()
        sidecar.write_bytes(checksum)
        archive.write_bytes(archive.read_bytes() + b'changed')
        self.reject()

    def test_inner_record_must_match_both_receipt_and_release_plan(self):
        for change in [(VERSION, '0.0.0'), (COMMIT, 'b' * 40), ('arm64', 'x86_64'),
                       ('Apple notarization accepted.', 'No Apple notarization requested.'),
                       ('Signing:', 'Signing: ad-hoc\nSigning:')]:
            with self.subTest(change=change):
                self.package('arm64', change)
                self.reject()
        for members in [('other.txt',), ('./BUILD-INFO.txt', 'BUILD-INFO.txt'),
                        ('./BUILD-INFO.txt', '../unexpected')]:
            with self.subTest(members=members):
                self.package('arm64', members=members)
                self.reject()

    def test_missing_or_extra_files_and_wrong_release_revision(self):
        self.reject(COMMIT[:7])
        self.reject('b' * 40)
        for folder in (self.signed, self.assets):
            for name, data in snapshot(folder).items():
                if name != 'other.deb':
                    with self.subTest(folder=folder.name, missing=name):
                        (folder / name).unlink()
                        self.reject()
                        (folder / name).write_bytes(data)
        (self.signed / 'unexpected.tar.gz').write_bytes(b'extra')
        self.reject()


if __name__ == '__main__':
    unittest.main()
