import pytest

from shell_md.rtl import RTLDependencyError, rtl_dependencies_available, shape_inline_tokens
from markdown_it import MarkdownIt


def _inline_children(text: str):
    tokens = MarkdownIt().parse(text)
    return tokens[1].children


def test_english_is_unchanged_in_rtl_mode() -> None:
    children = _inline_children("Hello Shell-Md")
    assert shape_inline_tokens(children, enabled=True) == "Hello Shell-Md"


def test_rtl_dependency_error_is_clear_when_optional_imports_missing() -> None:
    if rtl_dependencies_available():
        pytest.skip("RTL dependencies are installed")
    children = _inline_children("سلام دنیا")
    with pytest.raises(RTLDependencyError):
        shape_inline_tokens(children, enabled=True)


def test_code_span_is_protected_from_rtl_reordering() -> None:
    children = _inline_children("سلام `print('hello')` دنیا")
    if not rtl_dependencies_available():
        pytest.skip("RTL dependencies are not installed")
    result = shape_inline_tokens(children, enabled=True)
    assert "print('hello')" in result
