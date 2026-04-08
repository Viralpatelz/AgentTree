"""Builds an in-memory hierarchy tree from config + scanned sessions."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class OrgNode:
    """A single node in the agent org chart."""
    role: str
    agent: str
    description: str = ""
    project: str = ""
    sessions: list = field(default_factory=list)
    children: list = field(default_factory=list)
    parent: Optional[str] = None

    @property
    def session_count(self):
        return len(self.sessions)

    @property
    def total_sessions(self):
        """Total sessions including all descendants."""
        total = self.session_count
        for child in self.children:
            total += child.total_sessions
        return total


def build_tree(config, sessions):
    """
    Build the org tree by combining config hierarchy with discovered sessions.
    Returns: (root_nodes: list[OrgNode], unmatched: list[AgentSession])
    """
    all_sessions = list(sessions)  # Copy so we can track unmatched
    matched_ids = set()

    root_nodes = []
    for node_config in config.get("hierarchy", []):
        node = _build_node(node_config, all_sessions, matched_ids, parent_role=None)
        root_nodes.append(node)

    # Collect unmatched sessions
    unmatched = [s for s in all_sessions if s.session_id not in matched_ids]

    return root_nodes, unmatched


def _build_node(node_config, sessions, matched_ids, parent_role=None):
    """Recursively build an OrgNode from config."""
    role = node_config.get("role", "Unknown")
    agent = node_config.get("agent", "unknown")
    description = node_config.get("description", "")
    project = node_config.get("project", "")

    node = OrgNode(
        role=role,
        agent=agent,
        description=description,
        project=project,
        parent=parent_role,
    )

    # Match sessions to this node
    for session in sessions:
        if session.session_id in matched_ids:
            continue

        if _session_matches(session, agent, project):
            node.sessions.append(session)
            matched_ids.add(session.session_id)

    # Build children recursively
    for child_config in node_config.get("children", []):
        child = _build_node(child_config, sessions, matched_ids, parent_role=role)
        node.children.append(child)

    return node


def _session_matches(session, agent, project):
    """Check if a session matches a node's agent type and project filter."""
    # Match by agent source type
    agent_lower = agent.lower()
    source_lower = session.source.lower()

    if agent_lower == "claude-code" and source_lower != "claude-code":
        return False
    if agent_lower == "antigravity" and source_lower != "antigravity":
        return False
    if agent_lower == "claude-chat":
        # claude-chat is a virtual bucket — no local logs, so never auto-matches
        return False

    # If project filter is specified, match against session project
    if project:
        return project.lower() in session.project.lower()

    # If no project filter, match all sessions of this agent type
    return True


def flatten_tree(nodes, depth=0):
    """Flatten the tree into a list of (node, depth) tuples for rendering."""
    result = []
    for node in nodes:
        result.append((node, depth))
        result.extend(flatten_tree(node.children, depth + 1))
    return result


def count_agents(nodes):
    """Count total unique agent roles in the tree."""
    count = len(nodes)
    for node in nodes:
        count += count_agents(node.children)
    return count
