# TiddlyWiki Export Toolkit

Offline command-line converter for single-file TiddlyWiki Classic and TW5
exports. It writes portable Markdown files or a JSON bundle and does not
contact external services.

> **Preview:** TiddlyWiki exports can contain private notes. Review output
> before sharing it. This tool is a best-effort converter and does not yet
> preserve every TiddlyWiki field, plugin, attachment, or rendering behavior.

## Quick start

Requires Python 3.11 or newer. The package uses only Python's standard library.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
tiddly-export examples/synthetic-classic.html --output exported-notes
```

Convert TW5 JSON tiddler stores or write a JSON interchange bundle:

```bash
tiddly-export examples/synthetic-tw5.html --output exported-json --format json
```

The input is opened read-only. Output directories are created as needed.
Markdown output includes YAML front matter for title, tags, dates, modifier,
and content type. Filenames use a normalized title plus a stable short hash to
avoid collisions.

## Supported formats

- **Classic:** tiddler entries stored in a `div` with a `tiddler` attribute
  and body text in a nested `pre` element.
- **TW5:** JSON tiddler objects inside a script element with class
  `tiddlywiki-tiddler-store`.

Both formats map to a common record containing title, text, tags, created,
modified, modifier, and type. Unknown metadata is currently omitted.

## Privacy

The converter runs locally and contains no upload or API integration. Use the
synthetic examples in `examples/` to explore the format. Never commit a real
wiki export or generated personal notes to a public repository. This project's
fixtures are invented and contain no personal notes.

## Limitations and roadmap

- Attachments and binary tiddlers are not exported.
- WikiLinks, macros, transclusions, plugins, and custom rendering are preserved
  only as source text; the output does not reproduce TiddlyWiki behavior.
- Metadata outside the normalized fields is not retained yet.
- Notion or other vendor-specific APIs are intentionally out of scope; Markdown
  and JSON are the portable interchange formats.
- Future work: broader Classic/TW5 fixtures, metadata preservation, attachment
  export, and import guidance for common note-taking tools.

## License

MIT. See [LICENSE](LICENSE).
