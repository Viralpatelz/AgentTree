import unittest
import os
import json
import tempfile
import shutil
from agenttree.scanner import scan_claude_code, AgentSession


class TestScanner(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_scan_empty_directory(self):
        """Scanning an empty directory should return no sessions."""
        sessions = scan_claude_code(self.tmpdir)
        self.assertEqual(len(sessions), 0)

    def test_scan_valid_jsonl(self):
        """Scanning a directory with a valid JSONL should return sessions."""
        project_dir = os.path.join(self.tmpdir, "test-project")
        os.makedirs(project_dir)

        # Create a fake JSONL session
        jsonl_path = os.path.join(project_dir, "session-abc123.jsonl")
        entries = [
            {"role": "user", "content": "Help me build a CLI tool"},
            {"role": "assistant", "content": "Sure, let's start with argparse."},
            {"role": "user", "content": "Add a subcommand for logging"},
        ]
        with open(jsonl_path, "w") as f:
            for entry in entries:
                f.write(json.dumps(entry) + "\n")

        sessions = scan_claude_code(self.tmpdir)
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].source, "claude-code")
        self.assertEqual(sessions[0].project, "test-project")
        self.assertEqual(sessions[0].message_count, 3)
        self.assertIn("Help me build", sessions[0].summary)

    def test_scan_nonexistent_directory(self):
        """Scanning a nonexistent directory should return empty list."""
        sessions = scan_claude_code("/nonexistent/path")
        self.assertEqual(len(sessions), 0)


if __name__ == "__main__":
    unittest.main()
