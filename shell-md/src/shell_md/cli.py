"""Command-line interface for Shell-Md."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

import typer
from pygments.styles import get_all_styles
from rich.console import Console

from shell_md import __version__
from shell_md.config import AVAILABLE_CODE_THEMES, DEFAULT_CODE_THEME
from shell_md.document import MarkdownDocument
from shell_md.renderer import render_content
from shell_md.rtl import RTLDependencyError

app = typer.Typer(
    name="shell-md",
    help="A cross-platform Markdown viewer with Persian/RTL support.",
    no_args_is_help=False,
    add_completion=True,
)
console = Console()


def _validate_theme(theme: str) -> str:
    available = set(get_all_styles())
    if theme not in available:
        raise typer.BadParameter(
            f"Unknown Pygments theme '{theme}'. Try one of: {', '.join(sorted(AVAILABLE_CODE_THEMES))}"
        )
    return theme


def _render_once(path: Path, *, rtl: bool, theme: str) -> None:
    document = MarkdownDocument.load(path)
    console.print(render_content(document.source, rtl=rtl, code_theme=theme))
    console.print(
        f"[dim] {document.path.name} · {document.line_count} lines · {document.word_count} words [/dim]"
    )


@app.command()
def main(
    path: Optional[Path] = typer.Argument(None, help="Markdown file or directory to open."),
    rtl: bool = typer.Option(False, "--rtl", help="Enable experimental Persian/Arabic RTL rendering."),
    tui: bool = typer.Option(False, "--tui", help="Open the full-screen interactive interface."),
    watch: bool = typer.Option(False, "--watch", help="Automatically reload when the file changes."),
    theme: str = typer.Option(DEFAULT_CODE_THEME, "--theme", help="Pygments code theme."),
    version: bool = typer.Option(False, "--version", help="Show the installed version."),
) -> None:
    """Render a Markdown file, or launch the interactive browser."""
    if version:
        console.print(f"Shell-Md {__version__}")
        raise typer.Exit()

    selected_theme = _validate_theme(theme)

    # No path starts the file-browser TUI. Directories also open in the TUI.
    if path is None or path.is_dir() or tui:
        from shell_md.tui import ShellMdApp

        root = path if path and path.is_dir() else (path.parent if path else Path.cwd())
        initial_file = path if path and path.is_file() else None
        ShellMdApp(
            root=root,
            initial_file=initial_file,
            rtl=rtl,
            code_theme=selected_theme,
            watch=watch,
        ).run()
        return

    try:
        if not watch:
            _render_once(path, rtl=rtl, theme=selected_theme)
            return

        previous_mtime: int | None = None
        console.print("[dim]Watching for changes. Press Ctrl+C to stop.[/dim]")
        while True:
            mtime = path.stat().st_mtime_ns
            if mtime != previous_mtime:
                previous_mtime = mtime
                console.clear()
                _render_once(path, rtl=rtl, theme=selected_theme)
            time.sleep(0.75)
    except KeyboardInterrupt:
        console.print("\n[dim]Stopped watching.[/dim]")
    except (OSError, UnicodeError, ValueError, RTLDependencyError) as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc
