from pathlib import Path

import pytest

from shell_md.document import MarkdownDocument


def test_load_document_metadata(tmp_path: Path) -> None:
    file = tmp_path / "sample.md"
    file.write_text("# Hello\n\nMarkdown viewer test", encoding="utf-8")
    document = MarkdownDocument.load(file)
    assert document.title == "Hello"
    assert document.line_count == 3
    assert document.word_count >= 4


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        MarkdownDocument.load(tmp_path / "missing.md")


def test_unsupported_extension_raises(tmp_path: Path) -> None:
    file = tmp_path / "sample.txt"
    file.write_text("hello", encoding="utf-8")
    with pytest.raises(ValueError):
        MarkdownDocument.load(file)
