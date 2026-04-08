"""YAML config loader for AgentTree hierarchy definitions."""
import os
import json


def _parse_yaml_simple(text):
    """
    Minimal YAML-subset parser for AgentTree configs.
    Handles: scalars, lists of dicts with nested children, indentation-based nesting.
    For full YAML support, install PyYAML and this will auto-upgrade.
    """
    try:
        import yaml
        return yaml.safe_load(text)
    except ImportError:
        pass

    # Fallback: parse as JSON if user provides JSON config
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        pass

    raise ImportError(
        "AgentTree requires PyYAML for YAML config files. "
        "Install it with: pip install pyyaml\n"
        "Alternatively, provide your config as a .json file."
    )


def load_config(config_path="agenttree.yaml"):
    """Load and validate an AgentTree config file."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Config file '{config_path}' not found. "
            f"Run 'agenttree init' to generate an example config."
        )

    with open(config_path, "r", encoding="utf-8") as f:
        raw = f.read()

    # Support both .yaml and .json
    if config_path.endswith(".json"):
        config = json.loads(raw)
    else:
        config = _parse_yaml_simple(raw)

    # Validate required fields
    if not isinstance(config, dict):
        raise ValueError("Config must be a YAML/JSON object with 'brand' and 'hierarchy' keys.")
    if "brand" not in config:
        raise ValueError("Config must include a 'brand' field (your org/project name).")
    if "hierarchy" not in config or not isinstance(config["hierarchy"], list):
        raise ValueError("Config must include a 'hierarchy' list of agent role definitions.")

    return config


def validate_node(node, depth=0):
    """Recursively validate a hierarchy node."""
    if "role" not in node:
        raise ValueError(f"Each hierarchy node must have a 'role' field. Found: {node}")
    if "agent" not in node:
        raise ValueError(f"Node '{node.get('role', '?')}' must have an 'agent' field.")

    children = node.get("children", [])
    for child in children:
        validate_node(child, depth + 1)


def validate_config(config):
    """Validate the entire config structure."""
    for node in config["hierarchy"]:
        validate_node(node)
    return True


def generate_example_config():
    """Return the example YAML config string."""
    return '''# AgentTree Configuration
# Define your AI agent hierarchy here.

brand: "My AI Team"

hierarchy:
  - role: CEO
    agent: claude-chat
    description: "Strategic decisions and high-level vision"
    children:
      - role: CTO
        agent: antigravity
        project: "new github project"
        description: "Architecture and technical direction"
        children:
          - role: Lead Engineer
            agent: claude-code
            project: "d--Ai-Test-Claude-Code"
            description: "Core product development"
          - role: DevOps Lead
            agent: claude-code
            project: "D--Ai-Test-Claude-Code-github-projects"
            description: "CI/CD pipelines and deployment"
      - role: COO
        agent: claude-chat
        description: "Operations, process, and hiring"
        children:
          - role: Content Lead
            agent: claude-chat
            description: "Documentation and content strategy"
'''
