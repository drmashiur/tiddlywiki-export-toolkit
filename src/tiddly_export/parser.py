"""Read-only parsers for TiddlyWiki Classic and TW5 single-file exports."""

from __future__ import annotations

import json
from html.parser import HTMLParser
from pathlib import Path


class WikiParseError(ValueError):
    """Raised when an export contains no supported tiddler store."""


class _ClassicParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.items: list[dict] = []
        self.current: dict | None = None
        self.depth = 0
        self.in_pre = False
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {key.lower(): value or "" for key, value in attrs}
        if tag.lower() == "div" and "tiddler" in attrs_dict:
            self.current = {
                "title": attrs_dict.get("tiddler", ""),
                "created": attrs_dict.get("created", ""),
                "modified": attrs_dict.get("modified", ""),
                "modifier": attrs_dict.get("modifier", ""),
                "tags": attrs_dict.get("tags", ""),
                "type": attrs_dict.get("type", ""),
            }
            self.depth = 1
            self.text_parts = []
        elif self.current is not None:
            if tag.lower() == "div":
                self.depth += 1
            elif tag.lower() == "pre":
                self.in_pre = True
                self.text_parts = []

    def handle_endtag(self, tag: str) -> None:
        if self.current is None:
            return
        if tag.lower() == "pre" and self.in_pre:
            self.current["text"] = "".join(self.text_parts)
            self.in_pre = False
        elif tag.lower() == "div":
            self.depth -= 1
            if self.depth <= 0:
                self.current.setdefault("text", "")
                self.items.append(self.current)
                self.current = None

    def handle_data(self, data: str) -> None:
        if self.current is not None and self.in_pre:
            self.text_parts.append(data)


class _TW5Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.json_depth = 0
        self.parts: list[str] = []
        self.items: list[dict] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "script":
            return
        values = {key.lower(): value or "" for key, value in attrs}
        classes = values.get("class", "").split()
        if "tiddlywiki-tiddler-store" in classes:
            self.json_depth += 1
            self.parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self.json_depth:
            self.json_depth -= 1
            raw = "".join(self.parts).strip()
            if raw:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    self.items.extend(item for item in parsed if isinstance(item, dict))
                elif isinstance(parsed, dict):
                    self.items.append(parsed)

    def handle_data(self, data: str) -> None:
        if self.json_depth:
            self.parts.append(data)

    def handle_entityref(self, name: str) -> None:
        if self.json_depth:
            self.parts.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self.json_depth:
            self.parts.append(f"&#{name};")


def parse_export(path: Path) -> list[dict]:
    """Parse a local TiddlyWiki export without modifying or uploading it."""
    parser5 = _TW5Parser()
    parser5.feed(path.read_text(encoding="utf-8", errors="replace"))
    if parser5.items:
        items = parser5.items
    else:
        classic = _ClassicParser()
        classic.feed(path.read_text(encoding="utf-8", errors="replace"))
        items = classic.items
    normalized = [normalize_tiddler(item) for item in items]
    normalized = [item for item in normalized if item["title"]]
    if not normalized:
        raise WikiParseError("No supported tiddlers found in this file.")
    return normalized


def normalize_tiddler(item: dict) -> dict:
    title = str(item.get("title", "")).strip()
    tags = item.get("tags", "")
    if isinstance(tags, str):
        tags = tags.split()
    elif not isinstance(tags, list):
        tags = []
    return {
        "title": title,
        "text": str(item.get("text", "")),
        "tags": [str(tag) for tag in tags],
        "created": str(item.get("created", "")),
        "modified": str(item.get("modified", "")),
        "modifier": str(item.get("modifier", "")),
        "type": str(item.get("type", "")),
    }
