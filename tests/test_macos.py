"""Acceptance checks for the extracted native macOS launcher."""
import os
from pathlib import Path
import platform
import plistlib
import re
import signal
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest


@unittest.skipUnless(sys.platform == 'darwin', 'Native macOS package acceptance')
class MacOSTests(unittest.TestCase):
    def test_packaged_architecture_and_deployment_target(self):
        binary = Path(os.environ['DNSP_TEST_BINARY']).resolve()
        for name in ('dnsp-modern', 'dnsp-macos', 'DNSProxy.app/Contents/MacOS/DNSProxy',
                     'DNSProxy.app/Contents/Helpers/dnsp-modern'):
            with self.subTest(executable=name):
                executable = binary.parent / name
                architectures = subprocess.check_output(
                    ['lipo', '-archs', str(executable)], text=True).strip()
                self.assertEqual(architectures, platform.machine())
                load_commands = subprocess.check_output(
                    ['otool', '-l', str(executable)], text=True)
                minimums = re.findall(r'^\s*minos\s+(\S+)', load_commands, re.M)
                self.assertEqual(len(minimums), 1, load_commands)
                self.assertEqual(tuple(int(part) for part in minimums[0].split('.'))[:2], (15, 0))
                libraries = subprocess.check_output(
                    ['otool', '-L', str(executable)], text=True).splitlines()[1:]
                self.assertTrue(libraries)
                for library in libraries:
                    path = library.strip().split(' (', 1)[0]
                    self.assertTrue(path.startswith(('/usr/lib/', '/System/Library/')), path)
                    self.assertNotIn('python', path.lower())

    def test_native_window_without_homebrew(self):
        root = Path(os.environ['DNSP_TEST_BINARY']).resolve().parent
        app = root / 'DNSProxy.app'
        launcher = app / 'Contents/MacOS/DNSProxy'
        probe = Path(__file__).with_name('check_macos_window.swift')
        env = dict(os.environ, PATH='/usr/bin:/bin:/usr/sbin:/sbin')
        help_text = subprocess.check_output([launcher, '--help'], env=env, text=True, timeout=15)
        self.assertIn('--diagnose', help_text)
        self.assertIn('--metrics-port', help_text)
        with tempfile.TemporaryDirectory() as work:
            check = Path(work) / 'check-window'
            subprocess.run(['xcrun', 'swiftc', '-swift-version', '5', probe, '-o', check],
                           check=True, timeout=90)
            with socket.socket() as listener:
                listener.bind(('127.0.0.1', 0))
                listener.listen()
                listener.settimeout(10)
                for options in ([], ['--metrics-port', str(listener.getsockname()[1])]):
                    with self.subTest(options=options), subprocess.Popen(
                            [launcher, *options], cwd=work, env=env) as process:
                        try:
                            if options:
                                # Read-only mode must request metrics on the chosen local port.
                                connection, _ = listener.accept()
                                with connection:
                                    connection.settimeout(5)
                                    with connection.makefile('rb') as stream:
                                        self.assertTrue(stream.readline(512).startswith(b'GET /metrics HTTP/1.'))
                            subprocess.run([check, str(process.pid), launcher], check=True, timeout=30)
                            self.assertIsNone(process.poll())
                        finally:
                            if process.poll() is None:
                                process.terminate()
                                try:
                                    process.wait(timeout=8)
                                except subprocess.TimeoutExpired:
                                    process.kill()
                                    raise
        subprocess.run(['codesign', '--verify', '--deep', '--strict', app], check=True)

    def test_moved_finder_app_starts_through_launch_services(self):
        root = Path(os.environ['DNSP_TEST_BINARY']).resolve().parent
        with tempfile.TemporaryDirectory(prefix='DNSProxy moved app ') as temp:
            app = Path(temp) / 'DNSProxy.app'
            shutil.copytree(root / app.name, app)
            info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
            self.assertEqual(info['CFBundleShortVersionString'], (Path(__file__).resolve().parents[1] / 'VERSION').read_text().strip())
            # macOS offers the app's languages only if the built bundle declares them.
            declared = plistlib.loads((Path(__file__).resolve().parents[1] / 'packaging/macos/Desktop-Info.plist').read_bytes())
            self.assertEqual(info['CFBundleLocalizations'], declared['CFBundleLocalizations'])
            self.assertEqual(len(info['CFBundleLocalizations']), 10)
            for item in (root / 'dnsp-modern', root / 'dnsp-macos', app / 'Contents/Helpers/dnsp-modern'):
                subprocess.run(['codesign', '--verify', '--strict', str(item)], check=True)
            verify_app = ['codesign', '--verify', '--deep', '--strict', str(app)]
            subprocess.run(verify_app, check=True)
            # LaunchServices opens the moved bundle without the archive's other files.
            out, err = Path(temp) / 'stdout', Path(temp) / 'stderr'
            subprocess.run(['/usr/bin/open', '-n', '-W', '--stdout', str(out), '--stderr', str(err),
                            str(app), '--args', '--diagnose'], check=True, timeout=45)
            report = out.read_text()
            version = info['CFBundleShortVersionString']
            self.assertIn(f'DNSProxy {version}', report, err.read_text() if err.exists() else '')
            self.assertIn(f'Architecture: {platform.machine()}', report)
            self.assertIn('Monitor: native SwiftUI', report)
            self.assertIn('Bundle seal: valid', report)
            self.assertIn(f'Resolver: dnsp-modern {version}', report)
            self.assertNotIn(str(app), report)
            self.assertNotIn(str(app.resolve()), report)
            self.assertNotRegex(report, r'/(Users|private|var|opt|usr|Applications)/')
            subprocess.run(verify_app, check=True)
            # A substituted resource must invalidate the bundle seal.
            resource = app / 'Contents/Resources/MACOS-GUI.md'
            self.assertTrue(resource.is_file())
            with resource.open('a') as stream:
                stream.write('\n# modified copy\n')
            self.assertNotEqual(subprocess.run(verify_app, capture_output=True).returncode, 0)

    def test_launcher_from_another_directory_and_clean_shutdown(self):
        binary = Path(os.environ['DNSP_TEST_BINARY']).resolve()
        # A missing question with QDCOUNT=1 produces FORMERR without an upstream request.
        packet = b'\x12\x34\x01\x00\x00\x01' + b'\0' * 6
        with tempfile.TemporaryDirectory() as cwd, tempfile.TemporaryFile() as log:
            process = subprocess.Popen([str(binary.parent / 'Start-DNSProxy.command')],
                                       cwd=cwd, stdout=log, stderr=log)
            try:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline and process.poll() is None:
                    try:
                        for address, port in (('127.0.0.1', 5053), ('::1', 5053), ('127.0.0.1', 9090)):
                            with socket.create_connection((address, port), timeout=.2):
                                pass
                        break
                    except OSError:
                        time.sleep(.05)
                else:
                    log.seek(0)
                    self.fail(f'Packaged launcher failed to start: {log.read()!r}')

                for family, address in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
                    with self.subTest(address=address):
                        with socket.socket(family, socket.SOCK_DGRAM) as client:
                            client.settimeout(3)
                            client.sendto(packet, (address, 5053))
                            answer = client.recv(4096)
                        self.assertEqual(answer[:2], packet[:2])
                        self.assertEqual(answer[3] & 15, 1)
                        with socket.create_connection((address, 5053), timeout=3) as client:
                            client.sendall(struct.pack('!H', len(packet)) + packet)
                            client.shutdown(socket.SHUT_WR)
                            framed = b''
                            while chunk := client.recv(4096):
                                framed += chunk
                        self.assertEqual(framed, struct.pack('!H', len(answer)) + answer)
                process.send_signal(signal.SIGINT)
                self.assertEqual(process.wait(timeout=5), 0)
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)


if __name__ == '__main__':
    unittest.main()
