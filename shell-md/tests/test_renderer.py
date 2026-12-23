from rich.markdown import Markdown

from shell_md.renderer import render_content


def test_regular_markdown_returns_rich_markdown() -> None:
    rendered = render_content("# Heading\n\nA paragraph.")
    assert isinstance(rendered, Markdown)


def test_rtl_mode_returns_renderable_group() -> None:
    from rich.console import Group

    rendered = render_content("# Heading\n\nEnglish paragraph.", rtl=True)
    assert isinstance(rendered, Group)
