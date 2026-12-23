# Shell-Md

**Markdown, beautifully rendered in your terminal.**

Shell-Md is a cross-platform Markdown viewer for Linux, Windows, and macOS. Persian and
other right-to-left languages are a core design goal—not an afterthought. Read the
[Persian documentation](README_fa.md) as well.

> **Version 0.1.0 · Alpha.** The CLI renderer and first interactive browser are in place.
> Persian/RTL rendering is experimental and needs more testing across terminal emulators.

## What works in this first build

- Render Markdown in the terminal with Rich.
- Headings, paragraphs, lists, blockquotes, tables, links, inline code, and fenced code blocks.
- Syntax-highlighted code using Pygments themes.
- Full-screen Textual interface with a file tree and preview pane.
- Reload the preview manually (`R`) or automatically (`--watch`).
- Search for text in the open document (`Ctrl+F` in the TUI).
- Experimental Persian/Arabic shaping and BiDi rendering while keeping code blocks LTR.
- UTF-8 Markdown file loading, with UTF-8 BOM support.

## Requirements

- Python 3.10 or newer.
- A modern terminal with Unicode support.
- A font with Persian/Arabic glyphs for RTL documents.

## Install from source

```bash
git clone <your-repository-url>
cd shell-md
python -m venv .venv
```

Activate the virtual environment:

**Linux / macOS**
```bash
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

Install Shell-Md:
```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Usage

```bash
# Open the interactive file browser in the current directory
shell-md

# Render one Markdown file directly
shell-md README.md

# Render with experimental Persian/RTL processing
shell-md README.md --rtl

# Open a file in the full-screen interface
shell-md README.md --tui

# Open a directory in the full-screen interface
shell-md ./docs/

# Choose a code highlighting theme
shell-md README.md --theme nord

# Automatically re-render when the source file changes
shell-md README.md --watch

# Show version
shell-md --version
```

Available bundled theme suggestions: `monokai`, `dracula`, `nord`, `github-dark`,
`native`, and `one-dark` (other installed Pygments themes may also work).

## Keyboard shortcuts

| Key | Action |
|---|---|
| `Q` | Quit |
| `R` | Reload current document |
| `Ctrl+F` | Search for text in the current document |
| `Esc` | Close the search field |

## Persian and RTL support

RTL mode is enabled explicitly with `--rtl` in this alpha release. It uses
`arabic-reshaper` and `python-bidi` on parsed inline content rather than reversing raw
Markdown source. Fenced code blocks remain left-to-right. Tables, lists, headings, and
blockquotes retain their block structure.

This is not yet a claim of perfect RTL support. Inline emphasis/link styling is simplified
in RTL mode, and terminal emulators differ in their shaping, BiDi, and cell-width behavior.
See [docs/rtl-design.md](shell-md/docs/rtl-design.md) for the current design and limitations.

## Development

```bash
pytest
ruff check .
```

## Project structure

```text
src/shell_md/
├── cli.py          # CLI commands and options
├── config.py       # Shared settings and file extensions
├── document.py     # UTF-8 loading and document metadata
├── renderer.py     # Rich Markdown and RTL rendering
├── rtl.py          # Persian/Arabic shaping and BiDi helpers
└── tui.py          # Textual file browser and preview
```

## Roadmap

- [ ] Preserve bold, italic, links, and inline styles across RTL visual reordering.
- [ ] Improve nested-list and mixed-direction table layout.
- [ ] Add terminal-cell-width-aware line wrapping.
- [ ] Add image protocols where terminal support exists (Kitty/iTerm2/Sixel).
- [ ] Add table of contents and heading navigation.
- [ ] Add richer search with next/previous matches.
- [ ] Add theme settings for the whole TUI, not only code blocks.
- [ ] Add cross-platform CI for Linux, Windows, and macOS.
- [ ] Publish stable releases to PyPI.

## License

MIT. See [LICENSE](LICENSE).
