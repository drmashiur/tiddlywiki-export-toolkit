# Architecture

The converter has three local stages:

1. `parser.py` reads a single-file export and detects the TW5 JSON store or
   falls back to the Classic `div` store.
2. Parsed records are normalized to title, text, tags, timestamps, modifier,
   and content type.
3. `writers.py` writes one Markdown file per tiddler or a JSON bundle.

The CLI is in `cli.py`. It reads only the path supplied by the user, writes
only to the selected output directory, and makes no network requests. Source
files are not modified.

The format parsers intentionally avoid loading or executing bundled
JavaScript. This makes the tool useful for content extraction without
depending on a running TiddlyWiki application.
