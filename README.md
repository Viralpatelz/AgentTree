# AgentTree

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A CLI tool that maps your AI agent conversations (Claude Code, Antigravity/Gemini) into a corporate org chart hierarchy and exports it as a fully linked Obsidian vault.

## Why AgentTree

Developers running multiple AI agents across projects have zero visibility into how their agent ecosystem connects. AgentTree scans your local conversation logs, lets you assign corporate roles, and generates a knowledge graph you can browse in Obsidian.

## Installation

```bash
git clone https://github.com/Viralpatelz/AgentTree.git
cd AgentTree
pip install -e .
```

## Quick Start

```bash
# Generate a starter config
agenttree init

# Edit agenttree.yaml to define your hierarchy, then:

# Scan for conversation logs
agenttree scan

# View the ASCII org chart
agenttree tree

# Export as Obsidian vault
agenttree export
```

## Configuration

Define your agent hierarchy in `agenttree.yaml`:

```yaml
brand: "My AI Team"

hierarchy:
  - role: CEO
    agent: claude-chat
    description: "Strategic decisions"
    children:
      - role: CTO
        agent: antigravity
        project: "new github project"
        children:
          - role: Lead Engineer
            agent: claude-code
            project: "d--Ai-Test-Claude-Code"
```

**Supported agents:** `claude-code`, `antigravity`, `claude-chat`

## Commands

| Command | Description |
|---------|-------------|
| `agenttree init` | Generate example config |
| `agenttree scan` | Discover conversation logs |
| `agenttree tree` | ASCII org chart in terminal |
| `agenttree export` | Generate Obsidian vault |
| `agenttree export -o ~/MyVault/Agents` | Custom output path |

## Obsidian Integration

The exported vault includes:
- **`00-OrgChart.md`** — Mermaid diagram of the full hierarchy
- **Role notes** — YAML frontmatter, `[[wikilinks]]` to parent/children
- **Session notes** — Conversation metadata and summaries
- **Graph view** — Opens directly in Obsidian's graph view as a connected knowledge graph

## Data Sources

| Source | Location | Format |
|--------|----------|--------|
| Claude Code | `~/.claude/projects/*.jsonl` | JSON Lines |
| Antigravity | `~/.gemini/antigravity/brain/` | Text/JSONL |

All data stays local. AgentTree reads your existing logs — it never makes API calls.

## Changelog

### v0.1.0
- Initial release with scan, tree, and export commands.
- Claude Code and Antigravity/Gemini log scanning.
- ASCII org chart rendering with session counts.
- Obsidian vault export with wikilinks, frontmatter, and Mermaid diagrams.
