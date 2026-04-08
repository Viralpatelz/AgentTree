import unittest
import os
import json
import tempfile
import shutil
from agenttree.config import load_config, validate_config


class TestConfig(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_load_json_config(self):
        """JSON configs should load correctly."""
        config = {
            "brand": "Test Corp",
            "hierarchy": [
                {"role": "CEO", "agent": "claude-chat", "children": []}
            ]
        }
        path = os.path.join(self.tmpdir, "config.json")
        with open(path, "w") as f:
            json.dump(config, f)

        loaded = load_config(path)
        self.assertEqual(loaded["brand"], "Test Corp")

    def test_missing_config_raises(self):
        """Missing config file should raise FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            load_config("nonexistent.yaml")

    def test_validate_valid_config(self):
        """Valid config should pass validation."""
        config = {
            "brand": "Test",
            "hierarchy": [
                {"role": "CEO", "agent": "claude-chat", "children": [
                    {"role": "CTO", "agent": "antigravity"}
                ]}
            ]
        }
        self.assertTrue(validate_config(config))

    def test_validate_missing_role_raises(self):
        """Node without role should fail validation."""
        config = {
            "brand": "Test",
            "hierarchy": [
                {"agent": "claude-chat"}  # Missing 'role'
            ]
        }
        with self.assertRaises(ValueError):
            validate_config(config)


if __name__ == "__main__":
    unittest.main()
