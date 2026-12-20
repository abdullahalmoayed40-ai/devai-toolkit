import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import devai


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def test_multiple_files(self):
        (self.root / "a.py").write_text("print('hello')", encoding="utf8")
        (self.root / "b.txt").write_text("مرحبا", encoding="utf8")
        files = json.loads(devai.file_context(self.root, ["a.py", "b.txt"]))["files"]
        self.assertEqual(files[1], {"path": "b.txt", "content": "مرحبا"})

    def test_sensitive_path(self):
        (self.root / ".env").write_text("DATA=x")
        with self.assertRaises(devai.ToolkitError):
            devai.file_context(self.root, [".env"])

    def test_absolute_path(self):
        with self.assertRaises(devai.ToolkitError):
            devai.file_context(self.root, [str(self.root / "a.py")])

    def test_traversal(self):
        with self.assertRaises(devai.ToolkitError):
            devai.file_context(self.root, ["../outside.py"])

    def test_symlink_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside) / "private.txt"
            secret.write_text("example")
            (self.root / "link").symlink_to(secret)
            with self.assertRaises(devai.ToolkitError):
                devai.file_context(self.root, ["link"])

    def test_binary(self):
        (self.root / "image.bin").write_bytes(b"\x00\xff")
        with self.assertRaises(devai.ToolkitError):
            devai.file_context(self.root, ["image.bin"])

    def test_secret(self):
        # Synthetic credential-like text, not a real key.
        (self.root / "settings.py").write_text("password = 'synthetic-value'")
        with self.assertRaises(devai.ToolkitError):
            devai.file_context(self.root, ["settings.py"])

    def test_size_limit(self):
        (self.root / "large.txt").write_bytes(b"x" * (devai.MAX_BYTES + 1))
        with self.assertRaises(devai.ToolkitError):
            devai.file_context(self.root, ["large.txt"])

    def test_staged_only(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "source.py").write_text("print('staged')")
        subprocess.run(["git", "-C", str(self.root), "add", "source.py"], check=True)
        (self.root / "source.py").write_text("print('unstaged')")
        context = json.loads(devai.staged_context(self.root))["staged_diff"]
        self.assertIn("staged", context)
        self.assertNotIn("unstaged", context)

    def test_staged_sensitive_path(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / ".env").write_text("DATA=x")
        subprocess.run(["git", "-C", str(self.root), "add", ".env"], check=True)
        with self.assertRaises(devai.ToolkitError):
            devai.staged_context(self.root)


class ApiTests(unittest.TestCase):
    def test_extract_output(self):
        payload = {"status": "completed", "output": [
            {"type": "reasoning"},
            {"type": "message", "content": [{"type": "output_text", "text": "Review complete"}]},
        ]}
        self.assertEqual(devai.extract_text(payload), "Review complete")

    def test_no_output(self):
        with self.assertRaises(devai.ToolkitError):
            devai.extract_text({"status": "completed", "output": []})

    def test_mock_request(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps({
            "status": "completed",
            "output": [{"type": "message", "content": [{"type": "output_text", "text": "Hello"}]}],
        }).encode()
        with patch("devai.build_opener") as create:
            create.return_value.open.return_value = response
            self.assertEqual(devai.request_ai("Test prompt", "fake", "example-model"), "Hello")
            request = create.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, devai.ENDPOINT)
            self.assertFalse(json.loads(request.data)["store"])

    def test_preview_never_calls_api(self):
        with patch("devai.file_context", return_value='{"files": []}'), patch("devai.request_ai") as api:
            with contextlib.redirect_stdout(io.StringIO()) as stream:
                self.assertEqual(devai.main(["review", "--file", "example.py"]), 0)
            self.assertIn("Review the code", stream.getvalue())
            api.assert_not_called()

    def test_send_requires_credentials(self):
        with patch("devai.file_context", return_value="{}"), patch.dict(os.environ, {}, clear=True), patch("devai.request_ai") as api:
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(devai.main(["review", "--file", "example.py", "--send"]), 1)
            api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
