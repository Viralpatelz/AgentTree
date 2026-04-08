"""ASCII org chart renderer for terminal output."""


def render_tree(brand, root_nodes, unmatched=None):
    """Render the full org chart as an ASCII string."""
    lines = []
    lines.append(f"{brand} -- Agent Org Chart")
    lines.append("=" * 50)
    lines.append("")

    for i, node in enumerate(root_nodes):
        is_last = i == len(root_nodes) - 1
        _render_node(node, lines, prefix="", is_last=is_last)

    # Summary
    total_agents = _count_nodes(root_nodes)
    total_sessions = sum(n.total_sessions for n in root_nodes)
    lines.append("")
    lines.append(f"Total: {total_agents} agents, {total_sessions} conversations")

    # Unmatched sessions
    if unmatched:
        lines.append(f"Unassigned: {len(unmatched)} sessions not mapped to any role")

    lines.append("=" * 50)
    return "\n".join(lines)


def _render_node(node, lines, prefix="", is_last=True):
    """Recursively render a single node and its children."""
    # Connector characters
    if prefix == "":
        connector = ""
        child_prefix = ""
    else:
        connector = "\\-- " if is_last else "|-- "
        child_prefix = "    " if is_last else "|   "

    # Build the node line
    session_info = ""
    if node.session_count > 0:
        session_info = f" [{node.session_count} session{'s' if node.session_count != 1 else ''}]"

    agent_label = f"({node.agent})"
    desc = f" -- {node.description}" if node.description else ""

    lines.append(f"{prefix}{connector}{node.role} {agent_label}{session_info}{desc}")

    # Render children
    for i, child in enumerate(node.children):
        child_is_last = i == len(node.children) - 1
        _render_node(child, lines, prefix=prefix + child_prefix, is_last=child_is_last)


def _count_nodes(nodes):
    """Count all nodes in the tree."""
    count = len(nodes)
    for node in nodes:
        count += _count_nodes(node.children)
    return count


def render_scan_results(sessions):
    """Render discovered sessions as a formatted table."""
    lines = []
    lines.append(f"{'Source':<15} {'Project':<40} {'Messages':>8} {'Session ID'}")
    lines.append("-" * 95)

    for s in sorted(sessions, key=lambda x: x.source):
        project_display = s.project[:38] if len(s.project) > 38 else s.project
        lines.append(
            f"{s.source:<15} {project_display:<40} {s.message_count:>8} {s.session_id[:36]}"
        )

    lines.append("-" * 95)
    lines.append(f"Total: {len(sessions)} sessions discovered")
    return "\n".join(lines)
