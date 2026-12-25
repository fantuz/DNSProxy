"""Response validation and loopback HTTPS downloads preserve installed rules on failure."""
from contextlib import redirect_stderr, redirect_stdout
from email.message import Message
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import io
import os
from pathlib import Path
import ssl
import stat
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_modern import BINARY, OPENSSL

BASE = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('blocklist_updater', BASE/'scripts/update-blocklist.py')
UPDATER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(UPDATER)


class ResponseValidationTests(unittest.TestCase):
    body = b'ads.example\n'

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='dnsp-response-')
        self.addCleanup(directory.cleanup)
        self.target = Path(directory.name)/'installed.txt'
        self.target.write_bytes(b'original.example\n')

    def download(self, headers, digest=None, limit=len(body)):
        args = SimpleNamespace(url='https://feed.example/list', output=self.target, ca_file=None,
                               binary=BINARY, sha256=digest, max_bytes=limit)
        response = io.BytesIO(self.body)
        response.geturl = lambda: args.url
        response.status = 200
        response.headers = Message()
        response.headers['Content-Type'] = 'text/plain'
        for name, value in headers:
            response.headers[name] = value
        outcome = subprocess.CompletedProcess([], 0, 'blocklist_entries=1 ', '')
        with patch.object(UPDATER, 'build_opener') as opener, \
                patch.object(UPDATER.subprocess, 'run', return_value=outcome) as validator, \
                redirect_stdout(io.StringIO()):
            opener.return_value.open.return_value = response
            try:
                UPDATER.update(args)
            except ValueError:
                validator.assert_not_called()
                self.assertEqual(self.target.read_bytes(), b'original.example\n')
                self.assertEqual(list(self.target.parent.glob('.installed.txt.*')), [])
                raise
            validator.assert_called_once()
            self.assertEqual(self.target.read_bytes(), self.body)

    def test_invalid_or_ambiguous_lengths_stop_before_validation(self):
        length = ('Content-Length', str(len(self.body)))
        for headers in ([length, length], [length, ('Transfer-Encoding', 'chunked')],
                        [('Content-Length', 'unknown')], [('Content-Length', '-1')]):
            with self.subTest(headers=headers), self.assertRaisesRegex(ValueError, 'Invalid or ambiguous'):
                self.download(headers)

    def test_checksum_and_byte_limit_with_and_without_declared_length(self):
        digest = hashlib.sha256(self.body).hexdigest()
        for headers in ([], [('Content-Length', str(len(self.body)))]):
            with self.subTest(headers=headers):
                with self.assertRaisesRegex(ValueError, 'byte limit'):
                    self.download(headers, limit=len(self.body) - 1)
                with self.assertRaisesRegex(ValueError, 'SHA256 mismatch'):
                    self.download(headers, digest='0'*64)
                self.download(headers, digest=digest.upper())
                self.target.write_bytes(b'original.example\n')


class Feed(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/redirect':
            self.send_response(302)
            self.send_header('Location', self.server.redirect)
            self.end_headers()
            return
        body = self.server.body
        self.send_response(self.server.status)
        self.send_header('Content-Type', self.server.media)
        if self.server.content_range is not None:
            self.send_header('cOnTeNt-RaNgE', self.server.content_range)
        if self.path == '/chunked':
            self.send_header('Transfer-Encoding', 'chunked')
            body = f'{len(body):x}\r\n'.encode() + body + b'\r\n0\r\n\r\n'
        elif self.path != '/without-length':
            self.send_header('Content-Length', str(len(body)))
            if self.path == '/interrupted':
                body = body.splitlines(keepends=True)[0]
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def log_message(self, *_args):
        pass


class UpdaterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory(prefix='dnsp-feed-')
        cls.root = Path(cls.directory.name)
        cls.cert, key = cls.root/'ca.pem', cls.root/'ca.key'
        subprocess.run([OPENSSL, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                        '-keyout', str(key), '-out', str(cls.cert), '-subj', '/CN=localhost',
                        '-addext', 'subjectAltName=DNS:localhost'], check=True, timeout=15,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        cls.server = HTTPServer(('127.0.0.1', 0), Feed)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(cls.cert, key)
        cls.server.socket = context.wrap_socket(cls.server.socket, server_side=True)
        cls.worker = threading.Thread(target=cls.server.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True)
        cls.worker.start()
        cls.url = f'https://localhost:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join(timeout=3)
        cls.directory.cleanup()

    def setUp(self):
        self.target = self.root/'installed.txt'
        self.target.write_text('original.example\n')
        self.server.body, self.server.media = b'0.0.0.0 ads.example\n', 'text/plain'
        self.server.redirect = self.url + '/list'
        self.server.status, self.server.content_range = 200, None

    def run_update(self, *flags, url=None, output=None, binary=BINARY, in_process=False):
        command = [str(BASE/'scripts/update-blocklist.py'),
                   url or self.url + '/list', str(output or self.target),
                   '--ca-file', str(self.cert), *flags]
        if binary is not None:
            command += ['--binary', str(binary)]
        if not in_process:
            return subprocess.run([sys.executable, *command],
                                  text=True, capture_output=True, timeout=15)
        stdout, stderr = io.StringIO(), io.StringIO()
        code = 0
        with patch.object(sys, 'argv', command), redirect_stdout(stdout), redirect_stderr(stderr):
            try:
                UPDATER.main()
            except SystemExit as error:
                code = error.code
        return subprocess.CompletedProcess(command, code, stdout.getvalue(), stderr.getvalue())

    def assert_unchanged(self, result):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.target.read_text(), 'original.example\n')
        self.assertEqual(list(self.root.glob('.installed.txt.*')), [])

    def test_valid_download_preserves_permissions_and_replaces_after_validation(self):
        if os.name != 'nt':
            self.target.chmod(0o640)
        digest = hashlib.sha256(self.server.body).hexdigest()
        result = self.run_update('--sha256', digest)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.target.read_bytes(), self.server.body)
        if os.name != 'nt':
            self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o640)
        self.assertEqual(list(self.root.glob('.installed.txt.*')), [])

    def test_invalid_downloads_never_replace_the_current_file(self):
        for body, media in ((b'<html>error</html>', 'text/html'), (b'', 'text/plain'),
                            (b'# no domains\n', 'text/plain'), (b'bad..example\n', 'text/plain'),
                            (b'||ad.example^\n', 'text/plain'), (b'ad.example\0\n', 'text/plain')):
            with self.subTest(body=body):
                self.server.body, self.server.media = body, media
                self.assert_unchanged(self.run_update())
        self.server.body, self.server.media = b'ads.example\n', 'text/plain'
        self.assert_unchanged(self.run_update('--sha256', '0'*64))
        self.assert_unchanged(self.run_update('--max-bytes', '3'))

    def test_interrupted_download_keeps_previous_rules(self):
        self.server.body = b'first.example\nsecond.example\n'
        result = self.run_update(url=self.url + '/interrupted')
        self.assert_unchanged(result)
        self.assertIn('Incomplete download', result.stderr)

    def test_partial_or_non_200_responses_never_reach_validation(self):
        self.server.body = b'first.example\n'
        content_range = f'bytes 0-{len(self.server.body) - 1}/100'
        for status, header in ((206, content_range), (206, None), (200, content_range),
                               (200, ''), (201, None), (203, None)):
            for path in ('/list', '/redirect'):
                with self.subTest(status=status, content_range=header, path=path):
                    self.target.write_text('original.example\n')
                    self.server.status, self.server.content_range = status, header
                    outcome = subprocess.CompletedProcess([], 0, 'blocklist_entries=1 ', '')
                    with patch.object(UPDATER.subprocess, 'run', return_value=outcome) as validator:
                        result = self.run_update(url=self.url + path, in_process=True)
                    self.assert_unchanged(result)
                    validator.assert_not_called()
                    self.assertIn('200 OK' if status != 200 else 'Content-Range', result.stderr)

    def test_default_validator_ignores_working_directory_and_path(self):
        with tempfile.TemporaryDirectory(dir=self.root) as directory:
            working = Path(directory).resolve()
            (working/'dnsp-modern').touch()
            (working/'dnsp-modern.exe').touch()
            trusted = (self.root/'trusted-bundle').resolve()
            original_directory = Path.cwd()
            try:
                os.chdir(working)
                with patch.dict(os.environ, {'PATH': str(working)}), \
                        patch.object(UPDATER, '__file__', str(trusted/'update-blocklist.py')):
                    for platform, expected in (('linux', Path('/usr/bin/dnsp-modern')),
                                               ('darwin', trusted/'dnsp-modern'),
                                               ('win32', trusted/'dnsp-modern.exe')):
                        for missing in (False, True):
                            with self.subTest(platform=platform, missing=missing):
                                self.target.write_text('original.example\n')
                                outcome = subprocess.CompletedProcess([], 0, 'blocklist_entries=1 ', '')
                                with patch.object(sys, 'platform', platform), \
                                        patch.object(UPDATER.subprocess, 'run', return_value=outcome,
                                                     side_effect=FileNotFoundError('missing resolver')
                                                     if missing else None) as validator:
                                    result = self.run_update(binary=None, in_process=True)
                                validator.assert_called_once()
                                self.assertEqual(validator.call_args.args[0][0], str(expected))
                                if missing:
                                    self.assert_unchanged(result)
                                else:
                                    self.assertEqual(result.returncode, 0, result.stderr)
                                    self.assertEqual(self.target.read_bytes(), self.server.body)
            finally:
                os.chdir(original_directory)

    def test_explicit_relative_validator_is_resolved(self):
        with tempfile.TemporaryDirectory(dir=self.root) as directory:
            working = Path(directory).resolve()
            selected = working/'custom-resolver'
            selected.touch()
            original_directory = Path.cwd()
            try:
                os.chdir(working)
                outcome = subprocess.CompletedProcess([], 0, 'blocklist_entries=1 ', '')
                with patch.object(UPDATER.subprocess, 'run', return_value=outcome) as validator:
                    result = self.run_update(binary=Path('custom-resolver'), in_process=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                validator.assert_called_once()
                self.assertEqual(validator.call_args.args[0][0], str(selected))
            finally:
                os.chdir(original_directory)

    def test_complete_downloads_without_content_length(self):
        for path in ('/chunked', '/without-length'):
            with self.subTest(path=path):
                self.target.write_text('original.example\n')
                result = self.run_update(url=self.url + path)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.target.read_bytes(), self.server.body)

    def test_https_redirects_and_certificate_verification(self):
        result = self.run_update(url=self.url + '/redirect')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.target.write_text('original.example\n')
        self.server.redirect = f'http://localhost:{self.server.server_port}/list'
        self.assert_unchanged(self.run_update(url=self.url + '/redirect'))
        self.assert_unchanged(self.run_update(url='http://localhost/list'))
        self.assert_unchanged(self.run_update(url=f'https://127.0.0.1:{self.server.server_port}/list'))
        self.assert_unchanged(self.run_update('--ca-file', str(self.root/'absent.pem')))

    @unittest.skipIf(os.name == 'nt', 'Unprivileged Windows symlinks depend on host policy')
    def test_symlink_output_cannot_replace_another_file(self):
        alias = self.root/'link.txt'
        alias.symlink_to(self.target)
        try:
            self.assert_unchanged(self.run_update(output=alias))
            self.assertTrue(alias.is_symlink())
        finally:
            alias.unlink()


if __name__ == '__main__':
    unittest.main(verbosity=2)
