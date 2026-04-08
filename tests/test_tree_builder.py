import unittest
from agenttree.scanner import AgentSession
from agenttree.tree_builder import build_tree, count_agents, OrgNode


class TestTreeBuilder(unittest.TestCase):

    def _make_session(self, source="claude-code", project="test-project", sid="abc123"):
        return AgentSession(
            source=source, session_id=sid, project=project,
            project_path="/tmp/test", timestamp="2026-04-08T10:00:00",
            message_count=10, summary="Test session"
        )

    def test_build_simple_tree(self):
        """Build a tree with one root and one child."""
        config = {
            "brand": "Test Team",
            "hierarchy": [
                {
                    "role": "CEO",
                    "agent": "claude-chat",
                    "children": [
                        {
                            "role": "CTO",
                            "agent": "claude-code",
                            "project": "test-project",
                        }
                    ]
                }
            ]
        }
        sessions = [self._make_session()]
        roots, unmatched = build_tree(config, sessions)

        self.assertEqual(len(roots), 1)
        self.assertEqual(roots[0].role, "CEO")
        self.assertEqual(len(roots[0].children), 1)
        self.assertEqual(roots[0].children[0].role, "CTO")
        # Session should match CTO (claude-code + test-project)
        self.assertEqual(roots[0].children[0].session_count, 1)

    def test_unmatched_sessions(self):
        """Sessions that don't match any node should appear in unmatched."""
        config = {
            "brand": "Test",
            "hierarchy": [
                {"role": "CEO", "agent": "claude-chat"}
            ]
        }
        sessions = [self._make_session(source="claude-code", project="orphan")]
        roots, unmatched = build_tree(config, sessions)

        self.assertEqual(len(unmatched), 1)
        self.assertEqual(unmatched[0].project, "orphan")

    def test_count_agents(self):
        """Count total nodes in a tree."""
        config = {
            "brand": "Test",
            "hierarchy": [
                {
                    "role": "CEO", "agent": "claude-chat",
                    "children": [
                        {"role": "CTO", "agent": "antigravity"},
                        {"role": "COO", "agent": "claude-chat"},
                    ]
                }
            ]
        }
        roots, _ = build_tree(config, [])
        self.assertEqual(count_agents(roots), 3)

    def test_parent_tracking(self):
        """Child nodes should track their parent role."""
        config = {
            "brand": "Test",
            "hierarchy": [
                {
                    "role": "CEO", "agent": "claude-chat",
                    "children": [
                        {"role": "CTO", "agent": "antigravity"}
                    ]
                }
            ]
        }
        roots, _ = build_tree(config, [])
        self.assertIsNone(roots[0].parent)
        self.assertEqual(roots[0].children[0].parent, "CEO")


if __name__ == "__main__":
    unittest.main()
