"""Command-line interface for local wiki exports."""

from __future__ import annotations

import argparse
from pathlib import Path

from tiddly_export.parser import parse_export
from tiddly_export.writers import write_json, write_markdown


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert a local TiddlyWiki export to Markdown or JSON."
    )
    parser.add_argument("input", type=Path, help="path to a local single-file wiki export")
    parser.add_argument("--output", type=Path, default=Path("tiddly-output"))
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"input file not found: {args.input}")
    items = parse_export(args.input)
    count = (write_markdown(items, args.output) if args.format == "markdown"
             else write_json(items, args.output))
    print(f"Exported {count} tiddlers to {args.output} ({args.format}).")


if __name__ == "__main__":
    main()
