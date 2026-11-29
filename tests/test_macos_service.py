"""Native launchd acceptance; never change the runner's actual adapter DNS."""
import http.client
from pathlib import Path
import plistlib
import re
import socket
import ssl
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest

import test_modern as fixtures

ROOT = Path('/Library/Application Support/DNSProxy')
LABEL = 'net.fantuz.dnsproxy'


@unittest.skipUnless(sys.platform == 'darwin', 'Native macOS launchd acceptance')
class MacServiceTests(unittest.TestCase):
    def helper(self, *args, check=True):
        result = subprocess.run(['sudo', str(fixtures.BINARY.parent/'dnsp-macos'), *args],
                                text=True, capture_output=True, timeout=60)
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def pid(self):
        result = subprocess.run(['sudo', 'launchctl', 'print', 'system/' + LABEL],
                                text=True, capture_output=True, timeout=10)
        match = re.search(r'^\s*pid = (\d+)', result.stdout, re.M)
        return int(match[1]) if match else 0

    def assert_dns(self):
        packet = fixtures.query(28)
        for family, address in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
            with socket.socket(family, socket.SOCK_DGRAM) as client:
                client.settimeout(5)
                client.sendto(packet, (address, 53))
                answer = client.recv(4096)
            self.assertEqual(answer[:2], packet[:2])
            self.assertEqual(answer[3] & 15, 0)
            with socket.create_connection((address, 53), timeout=5) as client:
                client.sendall(struct.pack('!H', len(packet)) + packet)
                self.assertEqual(fixtures.Tests.tcp_frame(client)[3] & 15, 0)

    def test_launchd_lifecycle_unprivileged_dns_recovery_and_uninstall(self):
        import grp

        with tempfile.TemporaryDirectory() as directory:
            cert, key = Path(directory)/'localhost.crt', Path(directory)/'localhost.key'
            subprocess.run([fixtures.OPENSSL, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                            '-days', '1', '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost',
                            '-out', str(cert), '-keyout', str(key)], check=True, capture_output=True)
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.load_cert_chain(cert, key)
            with fixtures.HTTP(('127.0.0.1', 0), fixtures.DoH) as server:
                server.socket = context.wrap_socket(server.socket, server_side=True)
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                installed = False
                try:
                    blocklist = Path(directory)/'domains.txt'
                    blocklist.write_text('ads.example\n')
                    metrics_port = fixtures.unused_ports()[0]
                    self.helper('install', f'https://localhost:{server.server_port}/dns-query', '127.0.0.1', str(cert),
                                '--blocklist', str(blocklist), '--metrics-port', str(metrics_port))
                    installed = True
                    log = Path('/var/log/dnsp-modern.log').stat()
                    self.assertEqual(log.st_uid, 0)
                    self.assertEqual(log.st_gid, grp.getgrnam('nobody').gr_gid)
                    self.assertEqual(stat.S_IMODE(log.st_mode), 0o660)
                    opened = subprocess.run([
                        'sudo', '-u', 'nobody', '/bin/sh', '-c',
                        'set -e; exec 3<>/var/log/dnsp-modern.log; exec 3>&-',
                    ], capture_output=True, text=True, timeout=10)
                    self.assertEqual(opened.returncode, 0, opened.stderr)
                    self.assert_dns()
                    record = plistlib.loads(subprocess.check_output(['sudo', 'cat', str(ROOT/'installation.plist')]))
                    program = record['Service']['ProgramArguments']
                    self.assertEqual(program[program.index('-m') + 1], str(metrics_port))
                    connection = http.client.HTTPConnection('127.0.0.1', metrics_port, timeout=5)
                    try:
                        connection.request('GET', '/metrics')
                        response = connection.getresponse()
                        self.assertEqual(response.status, 200)
                        self.assertIn(b'dnsp_queries_total', response.read(65536))
                    finally:
                        connection.close()
                    pid = self.pid()
                    self.assertGreater(pid, 0)
                    from test_policy import question, exchange
                    self.assertEqual(exchange(53, question())[3] & 15, 5)
                    copied = ROOT/'policy-0.txt'
                    self.assertEqual(stat.S_IMODE(copied.stat().st_mode), 0o644)
                    blocklist.write_text('different.example\n')
                    subprocess.run(['sudo', 'cp', str(blocklist), str(copied)], check=True)
                    subprocess.run(['sudo', 'kill', '-HUP', str(pid)], check=True)
                    deadline = time.monotonic() + 8
                    while time.monotonic() < deadline:
                        if exchange(53, question())[3] & 15 == 0:
                            break
                        time.sleep(0.05)
                    else:
                        self.fail('launchd service policy did not reload')
                    self.assertEqual(self.pid(), pid)
                    identity = subprocess.check_output(['ps', '-o', 'user=', '-p', str(pid)], text=True).strip()
                    self.assertEqual(identity, 'nobody')
                    self.assertNotEqual(self.helper('install', check=False).returncode, 0)
                    self.helper('services')
                    self.assertIn('original DNS settings', self.helper('status').stdout)
                    invalid = self.helper('enable-dns', 'invalid-uuid', check=False)
                    self.assertNotEqual(invalid.returncode, 0)
                    self.assertIn('invalid service UUID', invalid.stderr)
                    self.assertFalse((ROOT/'dns-state.plist').exists())
                    job = Path('/Library/LaunchDaemons', LABEL + '.plist')
                    original = subprocess.check_output(['sudo', 'cat', str(job)])
                    changed = plistlib.loads(original)
                    changed['ProgramArguments'] = ['/usr/bin/false']
                    staged_job = Path(directory)/'changed-job.plist'
                    staged_job.write_bytes(plistlib.dumps(changed))
                    try:
                        subprocess.run(['sudo', 'cp', str(staged_job), str(job)], check=True)
                        refusal = self.helper('stop', check=False)
                        self.assertNotEqual(refusal.returncode, 0)
                        self.assertIn('ownership record', refusal.stderr)
                        self.assert_dns()
                    finally:
                        staged_job.write_bytes(original)
                        subprocess.run(['sudo', 'cp', str(staged_job), str(job)], check=True)
                    # External termination is recovered by launchd, retaining bound sockets.
                    subprocess.run(['sudo', 'kill', '-KILL', str(pid)], check=True)
                    deadline = time.monotonic() + 25
                    while time.monotonic() < deadline:
                        if self.pid() not in (0, pid):
                            self.assert_dns()
                            break
                        time.sleep(.25)
                    else:
                        self.fail('launchd did not recover the resolver')
                    self.helper('stop')
                    time.sleep(2)
                    self.assertEqual(self.pid(), 0)
                    self.assertNotEqual(self.helper('enable-dns', '11111111-1111-1111-1111-111111111111', check=False).returncode, 0)
                    self.assertFalse((ROOT/'dns-state.plist').exists())
                    for family, address in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
                        for kind in (socket.SOCK_DGRAM, socket.SOCK_STREAM):
                            with socket.socket(family, kind) as sock:
                                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                                sock.bind((address, 53))
                    self.helper('start')
                    self.assert_dns()
                    self.helper('restore-dns')  # Idempotent, no snapshot means no network changes.
                    # A synthetic, unavailable service exercises stop/uninstall guards.
                    from datetime import datetime, timedelta
                    state = {'Version': 1, 'Phase': 'Pending', 'Deadline': datetime.now() + timedelta(minutes=5),
                             'Entries': {'11111111-1111-1111-1111-111111111111': {
                                 'Before': {'Present': False, 'Configuration': {}},
                                 'After': {'Present': True, 'Configuration': {'ServerAddresses': ['127.0.0.1', '::1']}}}}}
                    staged = Path(directory)/'dns-state.plist'
                    staged.write_bytes(plistlib.dumps(state))
                    subprocess.run(['sudo', 'install', '-m', '600', str(staged), str(ROOT/'dns-state.plist')], check=True)
                    try:
                        self.helper('recover')  # Future Pending must not roll back yet.
                        state['Deadline'] = datetime.now() - timedelta(minutes=5)
                        staged.write_bytes(plistlib.dumps(state))
                        subprocess.run(['sudo', 'install', '-m', '600', str(staged), str(ROOT/'dns-state.plist')], check=True)
                        self.assertNotEqual(self.helper('recover', check=False).returncode, 0)
                        for command in ('stop', 'uninstall', 'restore-dns'):
                            self.assertNotEqual(self.helper(command, check=False).returncode, 0)
                        self.assertTrue((ROOT/'dns-state.plist').exists())
                        self.assert_dns()
                    finally:
                        # This is test-created synthetic state, not a real DNS snapshot.
                        subprocess.run(['sudo', 'rm', str(ROOT/'dns-state.plist')], check=True)
                    with Path('/var/log/dnsp-modern.log').open('ab') as log:
                        log.write(b'x' * (5 * 1024 * 1024))
                    self.helper('recover')
                    self.assertLessEqual(Path('/var/log/dnsp-modern.log.1').stat().st_size, 4 * 1024 * 1024)
                    self.assertLess(Path('/var/log/dnsp-modern.log').stat().st_size, 4 * 1024 * 1024)
                    self.assert_dns()
                finally:
                    if installed:
                        self.helper('uninstall')
                    server.shutdown()
                    worker.join(timeout=3)
        self.assertFalse(ROOT.exists())
        self.assertEqual(self.pid(), 0)

    def test_port_conflict_rolls_back_installation(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(('127.0.0.1', 53))
            result = self.helper('install', check=False)
            self.assertNotEqual(result.returncode, 0)
        self.assertFalse(ROOT.exists())
        for label in (LABEL, LABEL + '.recovery'):
            self.assertFalse(Path('/Library/LaunchDaemons', label + '.plist').exists())

    def test_invalid_metrics_ports_do_not_create_service(self):
        for arguments in (('--metrics-port', '-1'), ('--metrics-port', '53'),
                          ('--metrics-port', '65536'), ('--metrics-port', '9090x'),
                          ('--metrics-port',), ('--metrics-port', '9090', '--metrics-port', '9091')):
            with self.subTest(arguments=arguments):
                result = self.helper('install', *arguments, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(ROOT.exists())
                self.assertFalse(Path('/Library/LaunchDaemons', LABEL + '.plist').exists())


if __name__ == '__main__':
    unittest.main()
