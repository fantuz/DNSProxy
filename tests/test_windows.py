"""Native Windows acceptance: system DNS port, native client and console shutdown."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import signal
import socket
import ssl
import struct
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import test_modern as fixtures
from test_modern import BINARY, DoH, HTTP, QUERY, make_response, question_end, rr


class WindowsDoH(DoH):
    def do_POST(self):
        packet = self.rfile.read(int(self.headers['Content-Length']))
        response = make_response(packet)
        end = question_end(response)
        if response[end-4:end-2] == b'\0\1':
            response = (response[:6] + b'\0\1' + response[8:end] +
                        rr(1, b'\xc0\0\x02\x01') + response[end:])
        self.send_response(200)
        self.send_header('Content-Type', 'application/dns-message')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response)


@unittest.skipUnless(os.name == 'nt', 'Native Windows acceptance tests')
class WindowsTests(unittest.TestCase):
    @contextmanager
    def proxy(self):
        with HTTP(('127.0.0.1', 0), WindowsDoH) as server, tempfile.TemporaryFile() as log:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            process = fixtures.spawn_proxy([
                str(BINARY), '-l', '127.0.0.1', '-p', '53',
                '-s', f'http://127.0.0.1:{server.server_port}/dns-query',
            ], stderr=log)
            try:
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline and process.poll() is None:
                    try:
                        with socket.create_connection(('127.0.0.1', 53), timeout=.2):
                            break
                    except OSError:
                        time.sleep(.05)
                else:
                    log.seek(0)
                    self.fail(f'Port 53 startup failed: {log.read()!r}')
                yield process
            finally:
                if process.poll() is None:
                    process.send_signal(signal.CTRL_BREAK_EVENT)
                    process.wait(timeout=5)
                server.shutdown()
                worker.join(timeout=3)

    def test_actual_portable_launchers_dual_stack_and_clean_stop(self):
        # FORMERR is produced locally, so launcher defaults need no Internet.
        packet = b'\x12\x34\x01\x00\x00\x01' + b'\0' * 6
        shell = Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
        commands = [
            [os.environ['COMSPEC'], '/d', '/c', str(BINARY.parent/'Start-DNSProxy.cmd')],
            [str(shell), '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass',
             '-File', str(BINARY.parent/'Start-DNSProxy.ps1')],
        ]
        for command in commands:
            with self.subTest(launcher=command[-1]), tempfile.TemporaryDirectory() as cwd, tempfile.TemporaryFile() as log:
                # The CI parent is pwsh; let Windows PowerShell 5.1 construct
                # its own module paths. Cold shell/CLR startup on ARM64 is
                # separate from the resolver's DNS response deadlines below.
                environment = {key: value for key, value in os.environ.items()
                               if key.lower() != 'psmodulepath'}
                powershell = command[-1].lower().endswith('.ps1')
                startup_timeout = 45 if powershell else 15
                process = fixtures.spawn_proxy(command, cwd=cwd, stdin=subprocess.DEVNULL,
                                               stdout=log, stderr=log, env=environment)
                try:
                    deadline = time.monotonic() + startup_timeout
                    while time.monotonic() < deadline and process.poll() is None:
                        try:
                            for address in ('127.0.0.1', '::1'):
                                with socket.create_connection((address, 53), timeout=.2):
                                    pass
                            break
                        except OSError:
                            time.sleep(.05)
                    else:
                        log.seek(0)
                        self.fail(f'Launcher not ready within {startup_timeout}s: '
                                  f'exit_code={process.poll()}, output={log.read()!r}')
                    for family, address in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
                        with socket.socket(family, socket.SOCK_DGRAM) as client:
                            client.settimeout(3)
                            client.sendto(packet, (address, 53))
                            answer = client.recv(4096)
                        self.assertEqual(answer[:2], packet[:2])
                        self.assertEqual(answer[3] & 15, 1)
                        with socket.create_connection((address, 53), timeout=3) as client:
                            client.sendall(struct.pack('!H', len(packet)) + packet)
                            self.assertEqual(fixtures.Tests.tcp_frame(client), answer)
                    process.send_signal(signal.CTRL_BREAK_EVENT)
                    if not powershell:
                        process.wait(timeout=5)
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        try:
                            with socket.create_connection(('127.0.0.1', 53), timeout=.2):
                                pass
                        except OSError:
                            break
                        time.sleep(.05)
                    else:
                        self.fail('Launcher left the resolver running after console stop')
                    if powershell:
                        # Check the daemon's five-second listener deadline
                        # before allowing the PowerShell host to tear down.
                        try:
                            process.wait(timeout=15)
                        except subprocess.TimeoutExpired:
                            log.seek(0)
                            self.fail('PowerShell host did not exit after DNS listeners closed: '
                                      f'output={log.read()!r}')
                finally:
                    if process.poll() is None:
                        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
                        process.wait(timeout=5)

    def test_relocated_default_ca_and_hostname_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/'DNSProxy portable with spaces'
            folder.mkdir()
            for path in BINARY.parent.iterdir():
                if path.is_file():
                    shutil.copy2(path, folder/path.name)
            cert, key = folder/'ca-bundle.crt', Path(tmp)/'localhost.key'
            subprocess.run([
                fixtures.OPENSSL, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
                '-days', '1', '-subj', '/CN=localhost', '-addext', 'subjectAltName=DNS:localhost',
                '-out', str(cert), '-keyout', str(key),
            ], check=True, capture_output=True, timeout=10)
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.load_cert_chain(cert, key)
            with HTTP(('127.0.0.1', 0), WindowsDoH) as server:
                server.socket = context.wrap_socket(server.socket, server_side=True)
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                try:
                    with patch.object(fixtures, 'BINARY', folder/'dnsp-modern.exe'):
                        for host, expected in (('localhost', 0), ('wrong.invalid', 2)):
                            with self.subTest(host=host):
                                answer = fixtures.Tests().isolated_udp(
                                    f'https://{host}:{server.server_port}/dns-query',
                                    '--bootstrap-address', '127.0.0.1', env=os.environ)
                                self.assertEqual(answer[3] & 15, expected)
                finally:
                    server.shutdown()
                    worker.join(timeout=3)

    def test_port_53_udp_tcp_and_native_resolver(self):
        with self.proxy():
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.settimeout(3)
                client.sendto(QUERY, ('127.0.0.1', 53))
                answer = client.recv(4096)
                self.assertEqual(answer[:2], QUERY[:2])
                self.assertTrue(answer.endswith(b'\xc0\0\x02\x01'))
            with socket.create_connection(('127.0.0.1', 53), timeout=3) as client:
                client.sendall(struct.pack('!H', len(QUERY)) + QUERY)
                self.assertEqual(fixtures.Tests.tcp_frame(client), answer)
            resolved = subprocess.run([
                str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'),
                '-NoProfile', '-NonInteractive', '-Command',
                f'Resolve-DnsName windows-poc-{os.getpid()}.invalid. '
                '-Type A -Server 127.0.0.1 -DnsOnly -NoHostsFile -QuickTimeout '
                '| Select-Object -ExpandProperty IPAddress',
            ], capture_output=True, text=True, timeout=45)
            self.assertEqual(resolved.returncode, 0, resolved.stderr)
            self.assertIn('192.0.2.1', resolved.stdout)

    def test_listener_is_exclusive_and_console_stop_is_clean(self):
        with self.proxy() as process:
            other = subprocess.run([str(BINARY), '-l', '127.0.0.1', '-p', '53'],
                                   capture_output=True, timeout=5)
            self.assertNotEqual(other.returncode, 0)
            self.assertIn(b'role=dns_udp', other.stderr)
            process.send_signal(signal.CTRL_BREAK_EVENT)
            self.assertEqual(process.wait(timeout=5), 0)


if __name__ == '__main__':
    unittest.main()
