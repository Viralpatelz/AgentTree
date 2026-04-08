"""AgentTree CLI — subcommand entry point."""
import argparse
import sys
import os

from agenttree.config import load_config, validate_config, generate_example_config
from agenttree.scanner import scan_all
from agenttree.tree_builder import build_tree
from agenttree.renderer import render_tree, render_scan_results
from agenttree.obsidian_export import export_vault


def cmd_init(args):
    """Generate an example config file."""
    config_path = args.config
    if os.path.exists(config_path) and not args.force:
        print(f"Config file '{config_path}' already exists. Use --force to overwrite.")
        return

    with open(config_path, "w", encoding="utf-8") as f:
        f.write(generate_example_config())

    print(f"Created example config: {config_path}")
    print("Edit this file to define your agent hierarchy, then run 'agenttree tree'.")


def cmd_scan(args):
    """Scan and display discovered sessions."""
    print("Scanning for AI conversation logs...")
    sessions = scan_all()

    if not sessions:
        print("No sessions found. Make sure Claude Code or Antigravity has been used.")
        return

    print(render_scan_results(sessions))


def cmd_tree(args):
    """Display the ASCII org chart."""
    config = load_config(args.config)
    validate_config(config)

    sessions = scan_all()
    root_nodes, unmatched = build_tree(config, sessions)

    output = render_tree(config["brand"], root_nodes, unmatched)
    print(output)


def cmd_export(args):
    """Export the hierarchy as an Obsidian vault."""
    config = load_config(args.config)
    validate_config(config)

    sessions = scan_all()
    root_nodes, unmatched = build_tree(config, sessions)

    output_dir = args.output
    export_vault(config["brand"], root_nodes, unmatched, output_dir=output_dir)

    # Count generated files
    file_count = sum(len(files) for _, _, files in os.walk(output_dir))
    print(f"Obsidian vault exported to: {output_dir}/")
    print(f"Generated {file_count} notes.")
    print(f"Open this folder in Obsidian to view the knowledge graph.")


def main():
    parser = argparse.ArgumentParser(
        prog="agenttree",
        description="AgentTree -- Map your AI agents into a corporate org chart with Obsidian integration.",
    )
    parser.add_argument("--config", "-c", default="agenttree.yaml",
                        help="Path to config file (default: agenttree.yaml)")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- init ---
    init_parser = subparsers.add_parser("init", help="Generate an example config file")
    init_parser.add_argument("--force", "-f", action="store_true",
                             help="Overwrite existing config")
    init_parser.set_defaults(func=cmd_init)

    # --- scan ---
    scan_parser = subparsers.add_parser("scan", help="Scan for AI conversation logs")
    scan_parser.set_defaults(func=cmd_scan)

    # --- tree ---
    tree_parser = subparsers.add_parser("tree", help="Display the ASCII org chart")
    tree_parser.set_defaults(func=cmd_tree)

    # --- export ---
    export_parser = subparsers.add_parser("export", help="Export as an Obsidian vault")
    export_parser.add_argument("--output", "-o", default="agenttree-vault",
                               help="Output directory (default: agenttree-vault)")
    export_parser.set_defaults(func=cmd_export)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    try:
        args.func(args)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Config error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
