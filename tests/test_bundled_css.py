"""Bundled CSS and the ``subdivided_toctree_css`` config."""

from pathlib import Path
from urllib.parse import urlsplit

import pytest
from bs4 import BeautifulSoup
from test_subdivided_toctree import build_fixture, output_file, read_sidebar

import sphinx_subdivided_toctree

CSS_NAME = "subdivided_toctree.css"

# Exact Canonical/Furo rules from the spec.
CANONICAL_FURO_RULES = """\
.sidebar-tree .toctree-caption .caption {
    color: color-mix(
        in srgb,
        var(--color-sidebar-caption-text) 85%,
        var(--color-sidebar-background)
    );
    margin: 0;
}

.sidebar-tree li.toctree-caption:not(:first-child) {
    margin-top: var(--sidebar-item-spacing-vertical);
}

.sidebar-tree li.submenu-caption-group-end:not(:last-child)::after {
    background-color: var(--color-background-border);
    bottom: 0;
    content: "";
    height: 1px;
    left: var(--sidebar-item-spacing-horizontal);
    pointer-events: none;
    position: absolute;
    right: var(--sidebar-item-spacing-horizontal);
    z-index: 1;
}
"""

# Exact basic Ulwazi adaptation from the spec.
ULWAZI_RULES = """\
.p-side-navigation--raw-html .toctree-caption .caption {
    color: var(--vf-color-text-default);
    margin: 0;
}

.p-side-navigation--raw-html li.toctree-caption:not(:first-child) {
    margin-top: 0.5rem;
}

.p-side-navigation--raw-html li.submenu-caption-group-end:not(:last-child)::after {
    background-color: var(--vf-color-border-low-contrast);
    bottom: 0;
    content: "";
    height: 1px;
    left: 1.1875rem;
    pointer-events: none;
    position: absolute;
    right: 0;
    z-index: 1;
}
"""


def packaged_css_path():
    return Path(sphinx_subdivided_toctree.__file__).parent / "static" / CSS_NAME


def stylesheet_links(output, builder, docname="index"):
    page = output_file(output, builder, docname)
    soup = BeautifulSoup(page.read_text(), "html.parser")
    links = []
    for link in soup.find_all("link", attrs={"rel": "stylesheet"}):
        href = link.get("href")
        if isinstance(href, str) and CSS_NAME in urlsplit(href).path:
            links.append(href)
    return links


def test_bundled_css_contains_exact_spec_rules():
    css = packaged_css_path().read_text()
    assert CANONICAL_FURO_RULES in css
    assert ULWAZI_RULES in css
    # Deferred prototype leftovers that must not ship.
    assert "body.is-dark" not in css
    assert ":hover" not in css
    assert ":focus" not in css


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_bundled_css_copied_and_linked_by_default(builder, theme, tmp_path):
    output, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True, theme=theme
    )

    copied = output / "_static" / CSS_NAME
    assert copied.is_file()
    assert copied.read_text() == packaged_css_path().read_text()

    links = stylesheet_links(output, builder)
    assert len(links) == 1
    assert urlsplit(links[0]).path.endswith(CSS_NAME)


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_bundled_css_disabled_not_copied_or_linked(builder, theme, tmp_path):
    output, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True, theme=theme, css=False
    )

    assert not (output / "_static" / CSS_NAME).exists()
    assert stylesheet_links(output, builder) == []


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_css_setting_does_not_change_sidebar_structure(builder, theme, tmp_path):
    enabled, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True, theme=theme
    )
    disabled, _ = build_fixture(
        "positive",
        builder,
        tmp_path,
        warnings_as_errors=True,
        theme=theme,
        css=False,
    )

    for docname in [
        "index",
        "guide/index",
        "guide/one",
        "guide/child/deep",
        "guide/hidden",
        "sibling/leaf",
        "unrelated",
    ]:
        assert str(read_sidebar(enabled, builder, docname, theme)) == str(
            read_sidebar(disabled, builder, docname, theme)
        )

    # Captions and group-end markers stay active with the CSS disabled.
    sidebar = read_sidebar(disabled, builder, "index", theme)
    alpha = sidebar.find("span", class_="caption-text", string="Alpha")
    assert alpha is not None
    caption_item = alpha.find_parent("li")
    assert caption_item is not None
    direct_items = caption_item.parent.find_all("li", recursive=False)
    marked = [
        item
        for item in direct_items
        if "submenu-caption-group-end" in item.get("class", [])
    ]
    assert len(marked) == 3


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_css_disabled_failure_fixture_still_warns(builder, theme, tmp_path):
    _output, result = build_fixture(
        "mismatched", builder, tmp_path, mode="remove", theme=theme, css=False
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "expected 5 direct navigation entries, found 4" in warning
    assert "left unchanged" in warning
