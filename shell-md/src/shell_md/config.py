"""Project-wide constants and supported file types."""

from pathlib import Path

APP_NAME = "Shell-Md"
SUPPORTED_EXTENSIONS = {".md", ".markdown", ".mdown", ".mkd", ".mdx"}
DEFAULT_CODE_THEME = "monokai"
AVAILABLE_CODE_THEMES = {
    "monokai",
    "dracula",
    "nord",
    "github-dark",
    "native",
    "one-dark",
}


def is_markdown_file(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
