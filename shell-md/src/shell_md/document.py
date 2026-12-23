"""Markdown document loading and lightweight metadata extraction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from markdown_it import MarkdownIt

from shell_md.config import is_markdown_file


@dataclass(frozen=True, slots=True)
class MarkdownDocument:
    path: Path
    source: str
    title: str
    word_count: int
    line_count: int

    @classmethod
    def load(cls, path: Path) -> "MarkdownDocument":
        path = path.expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        if not path.is_file():
            raise IsADirectoryError(f"Expected a Markdown file, got a directory: {path}")
        if not is_markdown_file(path):
            raise ValueError(f"Unsupported file type: {path.suffix or '(no extension)'}")

        source = path.read_text(encoding="utf-8-sig")
        parser = MarkdownIt("commonmark", {"html": False}).enable("table").enable("strikethrough")
        tokens = parser.parse(source)
        title = path.stem
        for index, token in enumerate(tokens[:-1]):
            if token.type == "heading_open" and token.tag == "h1":
                inline = tokens[index + 1]
                if inline.type == "inline":
                    title = inline.content.strip() or title
                break

        visible_text = " ".join(token.content for token in tokens if token.type in {"inline", "fence", "code_block"})
        return cls(
            path=path,
            source=source,
            title=title,
            word_count=len(visible_text.split()),
            line_count=len(source.splitlines()),
        )
