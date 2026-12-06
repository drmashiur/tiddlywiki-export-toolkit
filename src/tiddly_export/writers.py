"""Write normalized tiddlers as Markdown or a JSON interchange bundle."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


def _safe_stem(title: str) -> str:
    stem = re.sub(r"[^\w.-]+", "-", title, flags=re.UNICODE).strip("-.")[:72]
    stem = stem or "untitled"
    suffix = hashlib.sha256(title.encode("utf-8")).hexdigest()[:8]
    return f"{stem}-{suffix}"


def write_markdown(items: list[dict], output: Path) -> int:
    output.mkdir(parents=True, exist_ok=True)
    for item in items:
        metadata = {key: item[key] for key in
                    ("title", "tags", "created", "modified", "modifier", "type")}
        front_matter = "\n".join(f"{key}: {json.dumps(value, ensure_ascii=False)}"
                                  for key, value in metadata.items())
        content = f"---\n{front_matter}\n---\n\n{item['text']}\n"
        (output / f"{_safe_stem(item['title'])}.md").write_text(content, encoding="utf-8")
    return len(items)


def write_json(items: list[dict], output: Path) -> int:
    output.mkdir(parents=True, exist_ok=True)
    target = output / "tiddlers.json"
    target.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(items)
