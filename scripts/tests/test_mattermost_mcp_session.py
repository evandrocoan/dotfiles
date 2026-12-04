"""Session setup must validate credentials before changing private files."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import tomllib
import unittest
from unittest import mock
import urllib.error


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "mattermost_mcp_session", ROOT / ".config/mattermost-mcp/set-session.py"
)
SESSION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SESSION)


class MattermostSessionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.state = Path(self.directory.name)
        self.config = self.state / "config.toml"
        self.original = (
            'model = "existing-model"\n\n'
            '[mcp_servers.gitlab]\nurl = "http://localhost:3002/mcp"\n\n'
            '[mcp_servers.mattermost]\ncommand = "docker"\nenabled = false\n'
        )
        self.config.write_text(self.original)
        self.environment = self.state / "mattermost.env"
        self.environment.write_text(
            "MATTERMOST_URL=https://chat.example.com\nMATTERMOST_TOKEN=old-session\n"
        )

    def run_setup(self, token="new-session\n", args=(), http_error=None):
        response = mock.MagicMock()
        response.__enter__.return_value = io.BytesIO(
            json.dumps({"id": "test-user", "username": "tester"}).encode()
        )
        opener = mock.Mock()
        opener.open.return_value = response
        if http_error is not None:
            opener.open.side_effect = http_error
        with (
            mock.patch.object(SESSION, "STATE_DIR", self.state),
            mock.patch.object(SESSION, "CONFIG_PATH", self.config),
            mock.patch.object(SESSION.sys, "argv", ["set-session.py", *args]),
            mock.patch.object(SESSION.sys.stdin, "isatty", return_value=True),
            mock.patch.object(SESSION.getpass, "getpass", return_value=token),
            mock.patch.object(SESSION.urllib.request, "build_opener", return_value=opener),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            SESSION.main()
        return opener.open.call_args.args[0]

    def test_renewal_accepts_trailing_newline_and_preserves_other_codex_settings(self):
        request = self.run_setup()
        self.assertEqual(request.full_url, "https://chat.example.com/api/v4/users/me")
        self.assertEqual(request.get_header("Authorization"), "Bearer new-session")
        self.assertIn("MATTERMOST_TOKEN=new-session\n", self.environment.read_text())
        after = tomllib.loads(self.config.read_text())
        before = tomllib.loads(self.original)
        before["mcp_servers"]["mattermost"]["enabled"] = True
        self.assertEqual(after, before)
        self.assertEqual(self.environment.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.config.stat().st_mode & 0o777, 0o600)

    def test_first_setup_uses_explicit_url_without_a_saved_environment(self):
        self.environment.unlink()
        request = self.run_setup(args=("--url", "https://new.example.com/"))
        self.assertEqual(request.full_url, "https://new.example.com/api/v4/users/me")
        self.assertIn("MATTERMOST_URL=https://new.example.com\n", self.environment.read_text())

    def test_rejected_session_changes_neither_credentials_nor_codex(self):
        original_environment = self.environment.read_bytes()
        error = urllib.error.HTTPError(
            "https://chat.example.com/api/v4/users/me", 401, "Unauthorized", {}, None
        )
        with self.assertRaisesRegex(SystemExit, "2"):
            self.run_setup(http_error=error)
        self.assertEqual(self.environment.read_bytes(), original_environment)
        self.assertEqual(self.config.read_text(), self.original)

    def test_embedded_header_control_characters_change_no_files(self):
        original_environment = self.environment.read_bytes()
        with self.assertRaisesRegex(SystemExit, "2"):
            self.run_setup(token="session\r\nInjected: header")
        self.assertEqual(self.environment.read_bytes(), original_environment)
        self.assertEqual(self.config.read_text(), self.original)

    def test_url_with_embedded_credentials_changes_no_files(self):
        original_environment = self.environment.read_bytes()
        with self.assertRaisesRegex(SystemExit, "2"):
            self.run_setup(args=("--url", "https://user:password@chat.example.com"))
        self.assertEqual(self.environment.read_bytes(), original_environment)
        self.assertEqual(self.config.read_text(), self.original)


if __name__ == "__main__":
    unittest.main()
