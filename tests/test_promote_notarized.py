"""Offline fixtures for the macOS release promotion gate."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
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
APP_ID = 'f8911204-ad35-43ce-a2f4-80a3d46d5abc'
IMAGE_ID = 'ae01817b-7d06-49fd-b6a0-1da512db98c9'
THIN = ('x86_64', 'arm64')
CPU = {'x86_64': 0x01000007, 'arm64': 0x0100000c}
APP = 'DNSProxy.app/Contents'
MONITOR = 'Finder monitor: native SwiftUI and Charts, no Homebrew required'
GTK = 'Optional GUI: GTK 4/PyGObject/Cairo from Homebrew; source included under gui/'


def fat(label, cpus=('x86_64', 'arm64'), magic=0xcafebabe, image=b'\xcf\xfa\xed\xfe', overlap=False):
    """A minimal universal file: the fat header, then one tiny 64-bit image per slice."""
    body = image + label
    offsets = [48 + index * (0 if overlap else len(body)) for index in range(len(cpus))]
    header = struct.pack('>II', magic, len(cpus))
    for cpu, offset in zip(cpus, offsets):
        header += struct.pack('>IIIII', CPU.get(cpu, 0x12), 0, offset, len(body), 0)
    return header.ljust(48, b'\0') + body * len(cpus)


NATIVE_FILES = {
    'dnsp-modern': (fat(b'resolver'), 0o755),
    'dnsp-macos': (fat(b'helper'), 0o755),
    f'{APP}/MacOS/DNSProxy': (fat(b'monitor'), 0o755),
    f'{APP}/Helpers/dnsp-modern': (fat(b'resolver'), 0o755),
    f'{APP}/Info.plist': (b'plist', 0o644),
    f'{APP}/Resources/MACOS-GUI.md': (b'guide', 0o644),
}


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
        self.package()
        # The two tested packages the native jobs uploaded. Promotion replaces them.
        self.thin = [f'dnsp-modern-{VERSION}-macos-{arch}{ext}' for arch in THIN
                     for ext in ('.tar.gz', '.tar.gz.sha256')]
        for name in self.thin:
            (self.assets / name).write_bytes(b'tested ' + name.encode())
        (self.assets / 'other.deb').write_bytes(b'unaffected')

    def package(self, arch='universal', change=None, members=('./BUILD-INFO.txt',), files=None, version=VERSION):
        # Regenerate both hashes after a deliberate metadata change so the
        # archive check, rather than a stale sidecar, must catch it.
        info = (f'DNSProxy {version}\nSource commit: {COMMIT}\nArchitecture: {arch}\n'
                f'Slices: x86_64 arm64\nCompilation profile: release\n{MONITOR}\n'
                'Signing: Developer ID Application signed. '
                'Apple notarization accepted. DNSProxy.app has a stapled ticket.\n'
                '\n[x86_64] DNSProxy 0.0.0\n[x86_64] Architecture: x86_64\n[arm64] Architecture: arm64\n')
        if change:
            info = info.replace(*change)
        archive = self.signed / f'dnsp-modern-{version}-macos-{arch}.tar.gz'
        with tarfile.open(archive, 'w:gz') as package:
            for name in members:
                item = tarfile.TarInfo(name)
                item.size = len(info.encode())
                package.addfile(item, io.BytesIO(info.encode()))
            for name, (data, mode) in (NATIVE_FILES if files is None else files).items():
                item = tarfile.TarInfo('./' + name)
                item.mode = mode
                if data is None:
                    item.type = tarfile.DIRTYPE
                    package.addfile(item)
                else:
                    item.size = len(data)
                    package.addfile(item, io.BytesIO(data))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        sidecar = self.signed / (archive.name + '.sha256')
        sidecar.write_bytes(f'{digest}  {archive.name}\n'.encode())
        receipt = self.signed / f'notarization-{arch}.json'
        receipt.write_text(json.dumps({'id': APP_ID, 'status': 'Accepted', 'commit': COMMIT,
                                       'arch': arch, 'sha256': digest}))
        image = self.signed / f'dnsp-modern-{version}-macos-{arch}.dmg'
        image.write_bytes(b'stapled disk image for ' + arch.encode())
        image_hash = hashlib.sha256(image.read_bytes()).hexdigest()
        (self.signed / (image.name + '.sha256')).write_bytes(f'{image_hash}  {image.name}\n'.encode())
        (self.signed / f'notarization-{arch}-dmg.json').write_text(json.dumps({
            'id': IMAGE_ID, 'status': 'Accepted', 'commit': COMMIT, 'arch': arch,
            'sha256': image_hash, 'archive_sha256': digest,
        }))
        return archive, sidecar, receipt

    def reject(self, commit=COMMIT):
        before = snapshot(self.assets)
        with self.assertRaises((ValueError, tarfile.TarError)):
            promotion.promote(self.signed, self.assets, commit)
        self.assertEqual(snapshot(self.assets), before)

    def test_cli_replaces_both_tested_archives_with_the_universal_archive_and_image(self):
        signed = snapshot(self.signed)
        expected = {name: data for name, data in snapshot(self.assets).items() if name not in self.thin}
        expected.update((name, data) for name, data in signed.items() if not name.endswith('.json'))
        self.assertEqual(set(expected), {'other.deb'} | {
            f'dnsp-modern-{VERSION}-macos-universal{ext}' for ext in ('.tar.gz', '.tar.gz.sha256', '.dmg', '.dmg.sha256')})
        subprocess.run([sys.executable, str(SCRIPT), 'signed', 'release-assets', COMMIT],
                       cwd=self.root, check=True, capture_output=True)
        self.assertEqual(snapshot(self.assets), expected)
        self.assertEqual(snapshot(self.signed), signed)
        self.assertEqual(set(self.root.iterdir()), {self.assets, self.signed})

    def test_image_bound_to_exact_archive_and_distinct_acceptance(self):
        receipt = self.signed / 'notarization-universal-dmg.json'
        data = json.loads(receipt.read_bytes())
        for key, value in [('id', APP_ID), ('status', 'In Progress'),
                           ('commit', 'b' * 40), ('sha256', 'c' * 64), ('archive_sha256', 'd' * 64),
                           ('arch', 'x86_64'), ('arch', 'arm64')]:
            with self.subTest(key=key, value=value):
                receipt.write_text(json.dumps({**data, key: value}))
                self.reject()
        receipt.write_text(json.dumps({k: v for k, v in data.items() if k != 'archive_sha256'}))
        self.reject()

    def test_tampered_or_untrusted_disk_image(self):
        image = self.signed / f'dnsp-modern-{VERSION}-macos-universal.dmg'
        for untrusted in (image.name, image.name.replace('.dmg', '.tar.gz'), 'stale.dmg'):
            with self.subTest(untrusted=untrusted):
                (self.assets / untrusted).write_bytes(b'from untrusted CI')
                self.reject()
                (self.assets / untrusted).unlink()
        image.write_bytes(b'changed after signing')
        self.reject()
        (self.signed / (image.name + '.sha256')).write_bytes(
            f'{hashlib.sha256(image.read_bytes()).hexdigest()}  {image.name}\n'.encode())
        self.reject()

    def test_wrong_or_duplicate_submission_leaves_both_packages_untouched(self):
        receipt = self.signed / 'notarization-universal.json'
        data = json.loads(receipt.read_bytes())
        for field, value in [('status', 'Invalid'), ('id', IMAGE_ID), ('id', IMAGE_ID.upper()), ('id', 'not-a-uuid'),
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
        archive, sidecar, _ = self.package()
        checksum = sidecar.read_bytes()
        for bad in (checksum.replace(b'universal', b'x86_64'), checksum * 2, b'0' * 64 + checksum[64:]):
            sidecar.write_bytes(bad)
            self.reject()
        sidecar.write_bytes(checksum)
        archive.write_bytes(archive.read_bytes() + b'changed')
        self.reject()

    def test_inner_record_must_match_both_receipt_and_release_plan(self):
        for change in [(f'DNSProxy {VERSION}', 'DNSProxy 0.0.0'), (COMMIT, 'b' * 40),
                       ('Architecture: universal', 'Architecture: arm64'),
                       ('Architecture: universal', 'Architecture: universal\nArchitecture: arm64'),
                       ('Slices: x86_64 arm64', 'Slices: arm64'), ('Slices: x86_64 arm64\n', ''),
                       ('Compilation profile: release', 'Compilation profile: baseline'),
                       ('Compilation profile:', 'Compilation profile: release\nCompilation profile:'),
                       (MONITOR, ''), (MONITOR, GTK), (MONITOR, MONITOR + '\n' + GTK),
                       (MONITOR, MONITOR + '\n' + MONITOR),
                       ('Apple notarization accepted.', 'No Apple notarization requested.'),
                       ('Signing:', 'Signing: ad-hoc\nSigning:')]:
            with self.subTest(change=change):
                self.package(change=change)
                self.reject()
        for members in [('other.txt',), ('./BUILD-INFO.txt', 'BUILD-INFO.txt'),
                        ('./BUILD-INFO.txt', '../unexpected')]:
            with self.subTest(members=members):
                self.package(members=members)
                self.reject()

    def test_native_release_needs_complete_executable_app_and_cli(self):
        self.package(files={})
        self.reject()
        for name, (data, mode) in NATIVE_FILES.items():
            for replacement in [None, (b'', mode), (None, mode)]:
                with self.subTest(path=name, replacement=replacement):
                    files = NATIVE_FILES.copy()
                    del files[name]
                    if replacement is not None:
                        files[name] = replacement
                    self.package(files=files)
                    self.reject()
            if mode == 0o755:
                for bad_mode in (0o644, 0o700, 0o775, 0o4755):
                    with self.subTest(path=name, mode=oct(bad_mode)):
                        self.package(files={**NATIVE_FILES, name: (data, bad_mode)})
                        self.reject()

    def test_every_executable_holds_exactly_the_two_supported_slices(self):
        thin = b'\xcf\xfa\xed\xfe' + b'one architecture only'
        broken = [thin, b'', fat(b'x', cpus=('arm64',)), fat(b'x', cpus=('arm64', 'arm64')),
                  fat(b'x', cpus=('x86_64', 'ppc')), fat(b'x', cpus=('x86_64', 'arm64', 'arm64')),
                  fat(b'x', magic=0xcafebabf), fat(b'x', image=b'\xce\xfa\xed\xfe'),
                  fat(b'x', overlap=True), fat(b'x')[:-1], fat(b'x')[:40]]
        for name, (_, mode) in NATIVE_FILES.items():
            if mode != 0o755:
                continue
            for index, data in enumerate(broken):
                with self.subTest(path=name, case=index):
                    self.package(files={**NATIVE_FILES, name: (data, mode)})
                    self.reject()
        # The two real layouts lipo writes: either slice may come first.
        for order in (('x86_64', 'arm64'), ('arm64', 'x86_64')):
            promotion.check_universal('fixture', fat(b'x', cpus=order))

    def test_native_release_rejects_aliases_and_legacy_contents(self):
        for name in ('./dnsp-modern', f'{APP}/MacOS/dnsproxy', 'DNSProxy.app', f'{APP}/Resources',
                     'gui/dnsp-gui-macos',
                     f'{APP}/Resources/gui/launcher.py', 'update-blocklist.py'):
            with self.subTest(member=name):
                self.package(files={**NATIVE_FILES, name: (b'extra', 0o755)})
                self.reject()

    def test_historical_archive_can_still_be_inspected(self):
        legacy = {name: data for name, data in NATIVE_FILES.items() if '/Resources/' not in name}
        legacy.update({'gui/dnsp-gui-macos': (b'launcher', 0o755),
                       f'{APP}/Resources/gui/launcher.py': (b'gtk', 0o644),
                       'update-blocklist.py': (b'updater', 0o644)})
        archive, _, _ = self.package('arm64', (MONITOR, GTK), files=legacy, version='4.15.1')
        for stale in self.signed.glob('*4.15.1*'):
            self.addCleanup(stale.unlink, missing_ok=True)
        promotion.check_build(archive, '4.15.1', COMMIT, 'arm64')
        with self.assertRaises(ValueError):
            promotion.check_build(archive, '4.15.1', 'b' * 40, 'arm64')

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
