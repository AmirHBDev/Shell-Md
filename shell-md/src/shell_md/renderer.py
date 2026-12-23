"""Markdown rendering for plain CLI output and the interactive viewer."""

from __future__ import annotations

from pathlib import Path
from markdown_it import MarkdownIt
from markdown_it.token import Token
from rich import box
from rich.console import Group, RenderableType
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from shell_md.config import DEFAULT_CODE_THEME
from shell_md.document import MarkdownDocument
from shell_md.rtl import RTLDependencyError, shape_inline_tokens


PARSER = MarkdownIt("commonmark", {"html": False}).enable("table").enable("strikethrough")


def _matching_close(tokens: list[Token], start: int) -> int:
    """Find the matching closing token for a nested Markdown block."""
    opening = tokens[start]
    depth = 0
    for index in range(start, len(tokens)):
        token = tokens[index]
        if token.type == opening.type:
            depth += 1
        elif token.type == opening.type.replace("_open", "_close"):
            depth -= 1
            if depth == 0:
                return index
    return len(tokens) - 1


def _inline_text(token: Token, rtl: bool) -> Text:
    children = token.children or []
    text = shape_inline_tokens(children, enabled=rtl)
    output = Text(text)
    search_from = 0
    for child in children:
        if child.type != "code_inline" or not child.content:
            continue
        start = text.find(child.content, search_from)
        if start >= 0:
            output.stylize("bold cyan", start, start + len(child.content))
            search_from = start + len(child.content)
    return output


def _render_table(tokens: list[Token], start: int, end: int, rtl: bool) -> Table:
    table = Table(box=box.SIMPLE_HEAVY, show_header=True, header_style="bold cyan", expand=True)
    headers: list[str] = []
    rows: list[list[str]] = []
    current_row: list[str] | None = None

    for token in tokens[start + 1 : end]:
        if token.type == "tr_open":
            current_row = []
        elif token.type == "inline" and current_row is not None:
            current_row.append(shape_inline_tokens(token.children or [], enabled=rtl))
        elif token.type == "tr_close" and current_row is not None:
            if not headers:
                headers = current_row
            else:
                rows.append(current_row)
            current_row = None

    column_count = max([len(headers), *(len(row) for row in rows)], default=0)
    if column_count == 0:
        return table
    if not headers:
        headers = [f"Column {index + 1}" for index in range(column_count)]
    headers += [f"Column {index + 1}" for index in range(len(headers), column_count)]
    for header in headers:
        table.add_column(header, justify="right" if rtl else "left", overflow="fold")
    for row in rows:
        row += [""] * (column_count - len(row))
        table.add_row(*row)
    return table


def _render_list(tokens: list[Token], start: int, end: int, rtl: bool) -> list[RenderableType]:
    ordered = tokens[start].type == "ordered_list_open"
    output: list[RenderableType] = []
    item_open = "list_item_open"
    index = 1
    cursor = start + 1

    while cursor < end:
        if tokens[cursor].type != item_open:
            cursor += 1
            continue
        item_end = _matching_close(tokens, cursor)
        inline_parts = [
            shape_inline_tokens(token.children or [], enabled=rtl)
            for token in tokens[cursor + 1 : item_end]
            if token.type == "inline"
        ]
        content = " ".join(part for part in inline_parts if part)
        marker = f"{index}. " if ordered else "• "
        output.append(Text(marker + content))
        index += 1
        cursor = item_end + 1

    return output


def _render_rtl_blocks(tokens: list[Token], code_theme: str) -> list[RenderableType]:
    output: list[RenderableType] = []
    index = 0

    while index < len(tokens):
        token = tokens[index]

        if token.type == "heading_open" and index + 1 < len(tokens):
            inline = tokens[index + 1]
            level = int(token.tag[1]) if token.tag.startswith("h") else 1
            heading = _inline_text(inline, rtl=True)
            heading.stylize({1: "bold bright_cyan", 2: "bold cyan", 3: "bold magenta"}.get(level, "bold"))
            output.extend([heading, Text(" ")])
            index += 3
            continue

        if token.type == "paragraph_open" and index + 1 < len(tokens):
            output.append(_inline_text(tokens[index + 1], rtl=True))
            output.append(Text("\n"))
            index += 3
            continue

        if token.type in {"fence", "code_block"}:
            lexer = (token.info or "text").split(maxsplit=1)[0]
            output.append(Syntax(token.content, lexer or "text", theme=code_theme, line_numbers=False, word_wrap=True))
            index += 1
            continue

        if token.type == "hr":
            output.append(Rule(style="dim"))
            index += 1
            continue

        if token.type == "blockquote_open":
            end = _matching_close(tokens, index)
            inner = _render_rtl_blocks(tokens[index + 1 : end], code_theme)
            output.append(Panel(Group(*inner), border_style="bright_black", box=box.ROUNDED, padding=(0, 1)))
            index = end + 1
            continue

        if token.type in {"bullet_list_open", "ordered_list_open"}:
            end = _matching_close(tokens, index)
            output.extend(_render_list(tokens, index, end, rtl=True))
            index = end + 1
            continue

        if token.type == "table_open":
            end = _matching_close(tokens, index)
            output.append(_render_table(tokens, index, end, rtl=True))
            index = end + 1
            continue

        if token.type == "html_block":
            if token.content.strip():
                output.append(Text(token.content.rstrip(), style="dim"))
            index += 1
            continue

        index += 1

    return output


def render_content(
    content: str,
    *,
    rtl: bool = False,
    code_theme: str = DEFAULT_CODE_THEME,
) -> RenderableType:
    """Create a Rich renderable from Markdown source."""
    if not rtl:
        return Markdown(content, code_theme=code_theme, hyperlinks=True)
    tokens = PARSER.parse(content)
    return Group(*_render_rtl_blocks(tokens, code_theme))


def render_document(
    path: Path,
    *,
    rtl: bool = False,
    code_theme: str = DEFAULT_CODE_THEME,
) -> tuple[MarkdownDocument, RenderableType]:
    document = MarkdownDocument.load(path)
    return document, render_content(document.source, rtl=rtl, code_theme=code_theme)
