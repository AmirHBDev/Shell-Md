# RTL rendering design

Shell-Md treats right-to-left rendering as a separate display concern. The Markdown
source is never rewritten on disk.

## Current implementation

- Markdown is parsed into block and inline tokens with `markdown-it-py`.
- Fenced code blocks are rendered as LTR syntax-highlighted blocks.
- Inline code spans are replaced with temporary LTR placeholders while the containing
  inline block is shaped and passed through the Unicode BiDi implementation.
- Tables, headings, lists, and blockquotes retain their block-level structure in RTL mode.

## Known limitations

- Inline emphasis and link styling are simplified in RTL mode.
- Nested lists are currently flattened at the first rendering level.
- Terminal emulators do not behave identically for Arabic shaping, BiDi controls,
  cursor movement, and terminal-cell width.
- Images are represented by their alternative text; terminal image protocols are not
  implemented in this initial version.

## Next engineering steps

1. Add mixed-direction golden tests for Persian, English, numbers, parentheses, URLs,
   punctuation, inline code, links, and nested emphasis.
2. Add terminal-cell-width-aware layout using `wcwidth`.
3. Implement direction-aware table column layout and preserve text styles across BiDi runs.
4. Test supported terminal emulators on Linux, Windows Terminal, and macOS.
