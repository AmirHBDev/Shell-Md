"""Textual-based full-screen Markdown browser."""

from __future__ import annotations

from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import DirectoryTree, Footer, Header, Input, RichLog, Static

from shell_md.config import is_markdown_file
from shell_md.document import MarkdownDocument
from shell_md.renderer import render_content


class ShellMdApp(App[None]):
    TITLE = "Shell-Md"
    SUB_TITLE = "Markdown, beautifully rendered in your terminal"
    CSS = """
    Screen { layout: vertical; }
    #main { height: 1fr; }
    #sidebar { width: 34; min-width: 24; border: round $primary; }
    #viewer { width: 1fr; border: round $primary; }
    #pathbar { height: 1; padding: 0 1; color: $text-muted; background: $panel; }
    #preview { height: 1fr; padding: 1 2; scrollbar-gutter: stable; }
    #search { display: none; dock: bottom; margin: 0 1; }
    #status { height: 1; padding: 0 1; color: $text-muted; }
    """
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "reload_document", "Reload"),
        ("ctrl+f", "show_search", "Search"),
        ("escape", "hide_search", "Close search"),
    ]

    def __init__(
        self,
        root: Path | None = None,
        initial_file: Path | None = None,
        *,
        rtl: bool = False,
        code_theme: str = "monokai",
        watch: bool = False,
    ) -> None:
        super().__init__()
        self.root = (root or Path.cwd()).expanduser().resolve()
        self.initial_file = initial_file.expanduser().resolve() if initial_file else None
        self.rtl = rtl
        self.code_theme = code_theme
        self.watch = watch
        self.current_file: Path | None = None
        self._last_mtime: int | None = None
        self._last_source = ""

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="main"):
            yield DirectoryTree(str(self.root), id="sidebar")
            with Vertical(id="viewer"):
                yield Static("Select a Markdown file from the tree", id="pathbar")
                yield RichLog(id="preview", wrap=True, highlight=True, markup=False)
                yield Static("Ctrl+F Search · R Reload · Q Quit", id="status")
        yield Input(placeholder="Search in current document and press Enter…", id="search")
        yield Footer()

    def on_mount(self) -> None:
        if self.initial_file and self.initial_file.exists():
            self.open_document(self.initial_file)
        if self.watch:
            self.set_interval(1.0, self._check_file_change)

    def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        if is_markdown_file(event.path):
            self.open_document(event.path)
        else:
            self.notify("Choose a Markdown file (.md, .markdown, .mdown).", severity="warning")

    def open_document(self, path: Path) -> None:
        try:
            document = MarkdownDocument.load(path)
            renderable = render_content(document.source, rtl=self.rtl, code_theme=self.code_theme)
        except Exception as exc:
            self.notify(str(exc), title="Could not open document", severity="error")
            return

        self.current_file = document.path
        self._last_source = document.source
        self._last_mtime = document.path.stat().st_mtime_ns
        self.query_one("#pathbar", Static).update(f"{document.path}  ·  {document.word_count} words")
        preview = self.query_one("#preview", RichLog)
        preview.clear()
        preview.write(renderable)

    def action_reload_document(self) -> None:
        if self.current_file:
            self.open_document(self.current_file)
            self.notify("Document reloaded", severity="information")

    def action_show_search(self) -> None:
        search = self.query_one("#search", Input)
        search.styles.display = "block"
        search.focus()

    def action_hide_search(self) -> None:
        search = self.query_one("#search", Input)
        search.value = ""
        search.styles.display = "none"
        self.query_one("#preview", RichLog).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id != "search":
            return
        query = event.value.strip()
        if not query or not self.current_file:
            self.action_hide_search()
            return
        count = self._last_source.casefold().count(query.casefold())
        self.notify(f"Found {count} occurrence(s) of {query!r}.", title="Search")
        self.action_hide_search()

    def _check_file_change(self) -> None:
        if not self.current_file or not self.current_file.exists():
            return
        try:
            mtime = self.current_file.stat().st_mtime_ns
            if self._last_mtime is not None and mtime != self._last_mtime:
                self.open_document(self.current_file)
                self.notify("File changed · preview updated", severity="information")
        except OSError:
            return
