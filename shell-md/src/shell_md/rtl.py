"""Experimental Persian/Arabic display helpers.

The Unicode Bidirectional Algorithm is applied to individual Markdown inline
blocks, not to the raw Markdown source. Fenced code blocks and inline code are
kept as left-to-right islands. This is intentionally a first implementation:
terminal emulators differ in shaping, BiDi, cursor and cell-width behaviour.
"""

from __future__ import annotations

import re
from typing import Iterable

from markdown_it.token import Token

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:  # pragma: no cover - depends on installation extras
    arabic_reshaper = None
    get_display = None

_ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
_PLACEHOLDER_RE = re.compile(r"SHELLMDCODE[0-9]{4}TOKEN")


class RTLDependencyError(RuntimeError):
    """Raised when RTL mode is requested without its rendering dependencies."""


def rtl_dependencies_available() -> bool:
    return arabic_reshaper is not None and get_display is not None


def _inline_content(children: Iterable[Token]) -> tuple[str, dict[str, str]]:
    """Flatten inline tokens while protecting code spans from BiDi reordering."""
    pieces: list[str] = []
    protected: dict[str, str] = {}
    code_index = 0

    for token in children:
        if token.type == "code_inline":
            placeholder = f"SHELLMDCODE{code_index:04d}TOKEN"
            protected[placeholder] = token.content
            pieces.append(placeholder)
            code_index += 1
        elif token.type in {"text", "html_inline"}:
            pieces.append(token.content)
        elif token.type in {"softbreak", "hardbreak"}:
            pieces.append("\n" if token.type == "hardbreak" else " ")
        elif token.type == "image":
            pieces.append(token.content or token.attrGet("alt") or "[image]")
        # Link labels are ordinary text children. Link destinations are deliberately
        # omitted from prose display; the original Markdown source remains untouched.

    return "".join(pieces), protected


def shape_inline_tokens(children: Iterable[Token], *, enabled: bool = True) -> str:
    """Return a terminal-oriented string for a Markdown inline token sequence."""
    raw, protected = _inline_content(children)
    if not enabled or not _ARABIC_RE.search(raw):
        result = raw
    else:
        if not rtl_dependencies_available():
            raise RTLDependencyError(
                "RTL support dependencies are missing. Install project dependencies with: "
                "python -m pip install -e . (or install python-bidi and arabic-reshaper)."
            )
        shaped = arabic_reshaper.reshape(raw)
        result = get_display(shaped)

    for placeholder, original in protected.items():
        result = result.replace(placeholder, original)
    return result
