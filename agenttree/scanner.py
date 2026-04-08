"""Log scanner for Claude Code and Antigravity/Gemini conversation data."""
import os
import json
import glob
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AgentSession:
    """Represents a single discovered AI conversation session."""
    source: str            # "claude-code" | "antigravity"
    session_id: str
    project: str           # Project directory name
    project_path: str      # Full filesystem path
    timestamp: str         # ISO format
    message_count: int
    summary: str           # First user message or overview excerpt


def scan_claude_code(base_path=None):
    """
    Scan Claude Code conversation logs from ~/.claude/projects/.
    Returns a list of AgentSession objects.
    """
    if base_path is None:
        base_path = os.path.join(os.path.expanduser("~"), ".claude", "projects")

    sessions = []
    if not os.path.exists(base_path):
        return sessions

    # Each subdirectory in projects/ is a project
    for project_dir in os.listdir(base_path):
        project_path = os.path.join(base_path, project_dir)
        if not os.path.isdir(project_path):
            # Could be a standalone .jsonl file
            if project_dir.endswith(".jsonl"):
                session = _parse_claude_jsonl(
                    os.path.join(base_path, project_dir),
                    project_name=project_dir.replace(".jsonl", ""),
                    project_path=base_path,
                )
                if session:
                    sessions.append(session)
            continue

        # Find all .jsonl session files inside the project dir
        for jsonl_file in glob.glob(os.path.join(project_path, "*.jsonl")):
            session = _parse_claude_jsonl(jsonl_file, project_dir, project_path)
            if session:
                sessions.append(session)

    return sessions


def _parse_claude_jsonl(filepath, project_name, project_path):
    """Parse a single Claude Code JSONL session file."""
    try:
        messages = []
        first_user_msg = ""
        timestamp = ""

        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    messages.append(entry)

                    # Extract first user message as summary
                    if not first_user_msg:
                        role = entry.get("role", "")
                        if role == "user":
                            content = entry.get("content", "")
                            if isinstance(content, list):
                                # Handle structured content blocks
                                for block in content:
                                    if isinstance(block, dict) and block.get("type") == "text":
                                        first_user_msg = block.get("text", "")[:200]
                                        break
                            elif isinstance(content, str):
                                first_user_msg = content[:200]

                    # Extract timestamp
                    if not timestamp and "timestamp" in entry:
                        timestamp = entry["timestamp"]

                except (json.JSONDecodeError, KeyError):
                    continue

        if not messages:
            return None

        # Derive session ID from filename
        session_id = os.path.splitext(os.path.basename(filepath))[0]

        # Fallback timestamp from file modification time
        if not timestamp:
            mtime = os.path.getmtime(filepath)
            timestamp = datetime.fromtimestamp(mtime).isoformat()

        return AgentSession(
            source="claude-code",
            session_id=session_id,
            project=project_name,
            project_path=project_path,
            timestamp=timestamp,
            message_count=len(messages),
            summary=first_user_msg or "(no summary available)",
        )

    except Exception:
        return None


def scan_antigravity(base_path=None):
    """
    Scan Antigravity/Gemini conversation logs from ~/.gemini/antigravity/brain/.
    Returns a list of AgentSession objects.
    """
    if base_path is None:
        base_path = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity", "brain")

    sessions = []
    if not os.path.exists(base_path):
        return sessions

    # Each subdirectory is a conversation ID
    for conv_id in os.listdir(base_path):
        conv_path = os.path.join(base_path, conv_id)
        if not os.path.isdir(conv_path):
            continue

        # Look for overview.txt in .system_generated/logs/
        overview_path = os.path.join(conv_path, ".system_generated", "logs", "overview.txt")
        summary = ""
        line_count = 0

        if os.path.exists(overview_path):
            try:
                with open(overview_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
                    line_count = len(lines)
                    # Take first few meaningful lines as summary
                    for line in lines[:10]:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            summary = line[:200]
                            break
            except Exception:
                pass

        # Fallback: check for any artifact files
        if not summary:
            for root, dirs, files in os.walk(conv_path):
                for f in files:
                    if f.endswith(".md"):
                        summary = f"Contains: {f}"
                        break
                if summary:
                    break

        # Get timestamp from directory modification time
        mtime = os.path.getmtime(conv_path)
        timestamp = datetime.fromtimestamp(mtime).isoformat()

        sessions.append(AgentSession(
            source="antigravity",
            session_id=conv_id,
            project="antigravity",
            project_path=conv_path,
            timestamp=timestamp,
            message_count=line_count,
            summary=summary or "(no summary available)",
        ))

    return sessions


def scan_all():
    """Scan all supported AI conversation sources."""
    sessions = []
    sessions.extend(scan_claude_code())
    sessions.extend(scan_antigravity())
    return sessions
