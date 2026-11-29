"""SCM acceptance using a real LocalService process and local HTTPS fixture."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import socket
import ssl
import struct
import subprocess
import tempfile
import threading
import time
import unittest
import uuid

import test_modern as fixtures


@unittest.skipUnless(os.name == 'nt', 'Native Windows SCM acceptance')
class ServiceTests(unittest.TestCase):
    def ps(self, text, check=True):
        executable = Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
        # The workflow runs in PowerShell 7. Its module path points at incompatible
        # assemblies for Windows PowerShell 5.1; let the child select its own.
        environment = {k: v for k, v in os.environ.items() if k.lower() != 'psmodulepath'}
        result = subprocess.run([str(executable), '-NoProfile', '-NonInteractive', '-Command',
                                 "$ErrorActionPreference='Stop'; " + text],
                                text=True, capture_output=True, timeout=45, env=environment)
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    @staticmethod
    def quoted(path):
        return "'" + str(path).replace("'", "''") + "'"

    @contextmanager
    def installed(self, policy=False):
        name = 'DNSProxy-CI-' + uuid.uuid4().hex[:10]
        source = Path(tempfile.mkdtemp())/'portable bundle'
        shutil.copytree(fixtures.BINARY.parent, source)
        try:
            cert, key = source/'ca-bundle.crt', source.parent/'localhost.key'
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
                try:
                    script = self.quoted(source/'Install-DNSProxyService.ps1')
                    args = f"-ServiceName {name} -Upstream https://localhost:{server.server_port}/dns-query -BootstrapAddress 127.0.0.1"
                    if policy:
                        blocklist = source.parent/'domains.txt'
                        blocklist.write_text('ads.example\n')
                        args += f' -BlocklistFile {self.quoted(blocklist)} -BlocklistReloadMs 0'
                    self.ps(f'& {script} {args}')
                    yield name, source
                finally:
                    state = Path(os.environ['ProgramData'])/name/'installation.json'
                    if state.exists():
                        victim = source.parent/'unrelated-data'
                        victim.mkdir()
                        sentinel = victim/'keep.txt'
                        sentinel.write_text('keep outside the installation')
                        junction = state.parent/'logs/outside-link'
                        self.ps(f"New-Item -ItemType Junction -Path {self.quoted(junction)} -Target {self.quoted(victim)} | Out-Null")
                        self.ps(f"& {self.quoted(source/'Uninstall-DNSProxyService.ps1')} -ServiceName {name}")
                        self.assertEqual(sentinel.read_text(), 'keep outside the installation')
                    server.shutdown()
                    worker.join(timeout=3)
        finally:
            shutil.rmtree(source.parent)

    def test_service_policy_copies_and_reloads_without_restart(self):
        from test_policy import question, exchange

        with self.installed(policy=True) as (name, _):
            self.assertEqual(exchange(53, question())[3] & 15, 5)
            before = self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip()
            path = Path(os.environ['ProgramFiles'])/name/'policy/list-0.txt'
            self.ps(f"[IO.File]::WriteAllText({self.quoted(path)}, 'different.example'); "
                    f"& sc.exe control {name} paramchange; if ($LASTEXITCODE) {{ throw 'SCM reload request failed' }}")
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if exchange(53, question())[3] & 15 == 0:
                    break
                time.sleep(0.05)
            else:
                self.fail('SCM policy reload did not take effect')
            after = self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip()
            self.assertEqual(after, before)
            self.assert_dns()

    def assert_dns(self):
        packet = fixtures.query(28)
        for family, host in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
            with socket.socket(family, socket.SOCK_DGRAM) as sock:
                sock.settimeout(3)
                sock.sendto(packet, (host, 53))
                self.assertEqual(sock.recv(4096)[3] & 15, 0)
            with socket.create_connection((host, 53), timeout=3) as sock:
                sock.sendall(struct.pack('!H', len(packet)) + packet)
                self.assertEqual(fixtures.Tests.tcp_frame(sock)[3] & 15, 0)

    def test_service_lifecycle_account_recovery_and_uninstall(self):
        with self.installed() as (name, source):
            service = json.loads(self.ps(f"Get-CimInstance Win32_Service -Filter \"Name='{name}'\" | Select-Object State,StartName,StartMode,ProcessId | ConvertTo-Json").stdout)
            self.assertEqual(service['State'], 'Running')
            self.assertEqual(service['StartName'].lower(), 'nt authority\\localservice')
            self.assertEqual(service['StartMode'], 'Auto')
            self.assert_dns()
            integration = Path(os.environ['ProgramFiles'])/name/'Set-DNSProxyDns.ps1'
            self.assertIn('No DNSProxy adapter configuration', self.ps(
                f"& {self.quoted(integration)} -ServiceName {name} -Action Status").stdout)
            self.ps(f"& {self.quoted(integration)} -ServiceName {name} -Action Enable -WhatIf")
            self.assertFalse((Path(os.environ['ProgramData'])/name/'dns-state.json').exists())
            # Read the runner's real configuration, then restore an already-original
            # snapshot. This exercises registry origin reads and real SYSTEM task
            # registration/removal without performing any adapter DNS writes.
            self.ps(f'''
                . {self.quoted(integration)} -ServiceName {name} -Action Status
                $ip = Get-NetIPAddress -IPAddress $env:DNSP_TEST_SECOND_ADDRESS | Select-Object -First 1
                $adapter = Get-NetAdapter -InterfaceIndex $ip.InterfaceIndex
                $g = $adapter.InterfaceGuid.ToString().Trim('{{','}}')
                $entries = @()
                foreach ($family in @('IPv4','IPv6')) {{
                    # The hosted NIC may have IPv6 unbound even though loopback
                    # IPv6 works. Read only families exposed by the DNS provider.
                    if (@(Get-DnsClientServerAddress -InterfaceIndex $adapter.ifIndex -AddressFamily $family).Count -eq 0) {{ continue }}
                    $entries += @{{Guid=$g; Family=$family; Before=(Read-AdapterDns $g $family);
                        After=@{{Mode='Static'; Servers=@($(if ($family -eq 'IPv4') {{'127.0.0.1'}} else {{'::1'}}))}}}}
                }}
                if (-not $entries.Count) {{ throw 'No adapter DNS configuration was tested' }}
                @{{Version=1; Phase='Active'; Deadline=[DateTime]::UtcNow.ToString('o'); Entries=$entries}} |
                    ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $statePath -Encoding UTF8
                $modify = Join-Path (Split-Path {self.quoted(integration)}) 'Set-DNSProxyService.ps1'
                $originalState = Get-Content -LiteralPath $statePath -Raw
                & $modify -ServiceName {name} -MetricsPort {fixtures.unused_ports()[0]}
                if ((Get-Content -LiteralPath $statePath -Raw) -cne $originalState) {{ throw 'Modified adapter settings' }}
                $blocked = $false
                try {{ & $modify -ServiceName {name} -Port 5300 }} catch {{ $blocked = $true }}
                if (-not $blocked) {{ throw 'Incompatible active adapter settings were accepted' }}
                & {self.quoted(integration)} -ServiceName {name} -Action Restore
                if (Test-Path -LiteralPath $statePath) {{ throw 'Restoration retained state' }}
                if (Get-ScheduledTask -TaskName '{name}-DNS-Recovery' -ErrorAction SilentlyContinue) {{ throw 'Recovery task was not removed' }}
            ''')
            # Duplicate install cannot replace an existing service or delete its files.
            duplicate = self.ps(f"& {self.quoted(source/'Install-DNSProxyService.ps1')} -ServiceName {name}", check=False)
            self.assertNotEqual(duplicate.returncode, 0)
            self.assert_dns()
            self.ps(f"Stop-Service {name}; (Get-Service {name}).WaitForStatus('Stopped',[TimeSpan]::FromSeconds(10))")
            time.sleep(4)  # Past the first recovery delay: intentional stop stays stopped.
            self.assertEqual(self.ps(f"(Get-Service {name}).Status").stdout.strip(), 'Stopped')
            for family, host in ((socket.AF_INET, '127.0.0.1'), (socket.AF_INET6, '::1')):
                for kind in (socket.SOCK_DGRAM, socket.SOCK_STREAM):
                    with socket.socket(family, kind) as sock:
                        sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                        sock.bind((host, 53))
            self.ps(f"Start-Service {name}; (Get-Service {name}).WaitForStatus('Running',[TimeSpan]::FromSeconds(10))")
            self.assert_dns()
            pid = int(self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout)
            self.ps(f'Stop-Process -Id {pid} -Force')
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                current = self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip()
                if current not in ('0', str(pid)):
                    try:
                        self.assert_dns()
                        break
                    except OSError:
                        pass
                time.sleep(.2)
            else:
                self.fail('SCM did not recover the terminated service')
            log = Path(os.environ['ProgramData'])/name/'logs/service.log'
            self.assertIn('event=listening', log.read_text())
        self.assertFalse((Path(os.environ['ProgramFiles'])/name).exists())
        self.assertFalse((Path(os.environ['ProgramData'])/name).exists())
        self.assertEqual(self.ps(f"@(Get-Service {name} -ErrorAction SilentlyContinue).Count").stdout.strip(), '0')

    def test_log_rotation_failure_keeps_dns_running_and_recovers(self):
        with self.installed() as (name, source):
            pid = self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip()
            log = Path(os.environ['ProgramData'])/name/'logs/service.log'
            previous = log.with_name('service.log.1')
            previous.mkdir()  # Deliberately deny replacement without altering service ACLs.
            try:
                with log.open('ab') as stream:
                    stream.write(b'x' * (4 * 1024 * 1024))
                time.sleep(3)
                self.assert_dns()
                self.assertEqual(self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip(), pid)
            finally:
                previous.rmdir()
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if previous.is_file() and 'event=service_log_resumed' in log.read_text():
                    break
                time.sleep(.2)
            else:
                self.fail('Logging did not resume after the rotation obstruction was removed')
            self.assert_dns()

    def test_reported_nonzero_exit_recovers_but_normal_stop_does_not(self):
        name = 'DNSProxy-CI-' + uuid.uuid4().hex[:10]
        with tempfile.TemporaryDirectory() as directory:
            log, marker = Path(directory)/'service.log', Path(directory)/'failed-once'
            binary = fixtures.BINARY.parent/'service-fixture.exe'
            command = f'"{binary}" --service {name} --service-log "{log}" "{marker}"'
            try:
                self.ps(f"New-Service -Name {name} -BinaryPathName {self.quoted(command)} | Out-Null; "
                        f"sc.exe failure {name} reset= 86400 actions= restart/3000/restart/10000/none/0; "
                        f"if ($LASTEXITCODE) {{ throw 'failure actions failed' }}; "
                        f"sc.exe failureflag {name} 1; "
                        f"if ($LASTEXITCODE) {{ throw 'failure flag failed' }}; Start-Service {name}")
                first = self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip()
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    current = self.ps(f"(Get-CimInstance Win32_Service -Filter \"Name='{name}'\").ProcessId").stdout.strip()
                    if current not in ('0', first) and marker.exists():
                        break
                    time.sleep(.2)
                else:
                    self.fail('SCM did not recover a reported service-specific error')
                self.ps(f'Stop-Service {name}')
                time.sleep(4)
                self.assertEqual(self.ps(f"(Get-Service {name}).Status").stdout.strip(), 'Stopped')
            finally:
                self.ps(f"Stop-Service {name} -ErrorAction SilentlyContinue; sc.exe delete {name}", check=False)

    def test_startup_conflict_rolls_back_installation(self):
        name = 'DNSProxy-CI-' + uuid.uuid4().hex[:10]
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind(('127.0.0.1', 53))
            result = self.ps(f"& {self.quoted(fixtures.BINARY.parent/'Install-DNSProxyService.ps1')} -ServiceName {name}", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Start-Service', result.stderr)
        self.assertFalse((Path(os.environ['ProgramFiles'])/name).exists())
        self.assertFalse((Path(os.environ['ProgramData'])/name).exists())


if __name__ == '__main__':
    unittest.main()
