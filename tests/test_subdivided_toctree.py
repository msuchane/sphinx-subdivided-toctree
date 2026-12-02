import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from fixture_captions import CHILD_CAPTION, HIDDEN_CAPTION, OMEGA_CAPTION

FIXTURES = Path(__file__).parent / "fixtures"
SPHINX_BUILD = os.environ.get("SPHINX_BUILD", "sphinx-build")


def fixture_python():
    sibling_python = Path(SPHINX_BUILD).with_name("python")
    return str(sibling_python) if sibling_python.is_file() else sys.executable


def build_fixture(
    fixture,
    builder,
    output_root,
    *,
    warnings_as_errors=False,
    enabled=True,
    mode=None,
    theme="canonical",
    css=True,
):
    variant = f"-{mode}" if mode else ""
    css_variant = "" if css else "-nocss"
    output = output_root / (
        f"{fixture}-{theme}-{builder}-"
        f"{'enabled' if enabled else 'baseline'}{variant}{css_variant}"
    )
    command = [SPHINX_BUILD, "-b", builder, "-D", "show_warning_types=1"]
    if warnings_as_errors:
        command.append("-W")
    command.extend([str(FIXTURES / fixture), str(output)])
    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    env["SUBMENU_CAPTIONS_THEME"] = theme
    if not enabled:
        env["DISABLE_SUBMENU_CAPTIONS"] = "1"
    if not css:
        env["DISABLE_SUBDIVIDED_TOCTREE_CSS"] = "1"
    if mode is not None:
        env["NAVIGATION_FILTER_MODE"] = mode
    if theme == "canonical":
        package_parent = output_root / "isolated-packages"
        canonical_package = package_parent / "canonical_sphinx"
        if not canonical_package.exists():
            interpreter = fixture_python()
            installed_package = Path(
                subprocess.check_output(
                    [
                        interpreter,
                        "-c",
                        "import canonical_sphinx; print(canonical_sphinx.__path__[0])",
                    ],
                    text=True,
                ).strip()
            )
            installed_metadata = Path(
                subprocess.check_output(
                    [
                        interpreter,
                        "-c",
                        "import importlib.metadata; "
                        "print(importlib.metadata.distribution('canonical-sphinx')._path)",
                    ],
                    text=True,
                ).strip()
            )
            package_parent.mkdir()
            shutil.copytree(installed_package, canonical_package)
            shutil.copytree(installed_metadata, package_parent / installed_metadata.name)
        env["PYTHONPATH"] = os.pathsep.join(
            filter(None, [str(package_parent), env.get("PYTHONPATH", "")])
        )
    result = subprocess.run(command, capture_output=True, text=True, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    return output, result


def output_file(output, builder, docname):
    if builder == "html":
        return output / f"{docname}.html"
    if docname == "index" or docname.endswith("/index"):
        return output / f"{docname}.html"
    return output / docname / "index.html"


def read_sidebar(output, builder, docname, theme="canonical"):
    page = output_file(output, builder, docname)
    soup = BeautifulSoup(page.read_text(), "html.parser")
    selector = (
        ".sidebar-tree"
        if theme == "canonical"
        else "nav.p-side-navigation--raw-html"
    )
    sidebar = soup.select_one(selector)
    assert sidebar is not None, f"No sidebar found in {page}"
    return sidebar


def assert_navigation_unchanged(output, baseline, builder, theme="canonical"):
    for docname in ["index", "guide/index", "guide/one", "unrelated"]:
        assert str(read_sidebar(output, builder, docname, theme)) == str(
            read_sidebar(baseline, builder, docname, theme)
        )


POSITIVE_DOCS = [
    "index",
    "guide/index",
    "guide/one",
    "guide/child/deep",
    "guide/hidden",
    "sibling/leaf",
    "unrelated",
]


# Source toctree groups of the positive fixture's "guide" branch, in order.
# Uncaptioned and empty groups render no caption item but still occupy positions.
POSITIVE_GUIDE_GROUPS = [
    ("Alpha", ["One", "Custom two"]),
    (None, ["Three", "Child", "One"]),
    (OMEGA_CAPTION, ["External example", "Four"]),
    (HIDDEN_CAPTION, ["Hidden entry"]),
    ("Empty caption", []),
]


def document_output_files(root):
    """Every generated file, minus rebuild metadata that cannot match across builds.

    ``.doctrees`` pickles embed absolute build paths and ``.buildinfo`` hashes the
    extension-registered ``subdivided_toctree_css`` value, so both differ between
    otherwise identical builds. Everything else is document output.
    """
    return {
        path.relative_to(root): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
        and ".doctrees" not in path.relative_to(root).parts
        and path.name != ".buildinfo"
    }


def assert_output_byte_identical(output, baseline):
    """Assert document output is byte-for-byte identical to the baseline."""
    assert document_output_files(output) == document_output_files(baseline)


def entry_anchor(item, theme):
    """The navigation anchor of a direct list item, per theme structure."""
    if theme == "ulwazi":
        nav_item = item.find("div", class_="nav-item", recursive=False)
        return nav_item.find("a", recursive=False) if nav_item else None
    return item.find("a", recursive=False)


def assert_group_end_markers(sidebar, caption, theme, expected_groups):
    """Assert caption placement and group-end markers in one navigation list.

    ``expected_groups`` describes the source toctrees rendering this list:
    one ``(caption or None, [entry link texts])`` per toctree, in source
    order. An inserted caption item precedes every nonempty captioned group;
    empty and uncaptioned groups render no caption item. Every nonempty
    captioned group must carry exactly one ``submenu-caption-group-end``
    marker, on its last original item; empty and uncaptioned groups carry
    none. Marked items keep their theme classes.
    """
    text = sidebar.find("span", class_="caption-text", string=caption)
    assert text is not None, f"No caption {caption!r} in sidebar"
    caption_item = text.find_parent("li")
    assert caption_item is not None
    assert "toctree-caption" in caption_item.get("class", [])
    items = caption_item.parent.find_all("li", recursive=False)

    position = 0
    for group_caption, entries in expected_groups:
        if group_caption and entries:
            item = items[position]
            assert "toctree-caption" in item.get("class", []), str(item)
            item_text = item.find("span", class_="caption-text")
            assert item_text is not None
            assert item_text.get_text(" ", strip=True) == group_caption
            position += 1
        for offset, expected in enumerate(entries):
            assert position < len(items), f"Missing entry {expected!r}"
            item = items[position]
            anchor = entry_anchor(item, theme)
            assert anchor is not None, str(item)
            assert anchor.get_text(" ", strip=True) == expected
            marked = "submenu-caption-group-end" in item.get("class", [])
            expected_marked = bool(group_caption) and offset == len(entries) - 1
            assert marked == expected_marked, str(item)
            if marked:
                classes = item.get("class", [])
                if theme == "canonical":
                    assert any(name.startswith("toctree-l") for name in classes)
                else:
                    assert "p-side-navigation__item" in classes
            position += 1
    assert position == len(items), [str(item) for item in items[position:]]


def assert_root_level_untouched(sidebar):
    """The root navigation level is never captioned or marked."""
    root_list = sidebar.find("ul")
    assert root_list is not None
    for item in root_list.find_all("li", recursive=False):
        assert "toctree-caption" not in item.get("class", []), str(item)
        assert "submenu-caption-group-end" not in item.get("class", []), str(item)


def assert_positive_fixture_groups(sidebar, theme):
    """Assert every caption group of the positive fixture, on every branch."""
    assert_group_end_markers(sidebar, "Alpha", theme, POSITIVE_GUIDE_GROUPS)
    assert_group_end_markers(
        sidebar, CHILD_CAPTION, theme, [(CHILD_CAPTION, ["Deep"])]
    )
    assert_group_end_markers(
        sidebar, "Sibling caption", theme, [("Sibling caption", ["Sibling leaf"])]
    )
    assert_root_level_untouched(sidebar)


def assert_positive_caption_items(sidebar, theme):
    generated = sidebar.select("li.toctree-caption")
    assert len(generated) == 5
    for item in generated:
        assert item.find("a") is None
        assert item.find("ul") is None
        assert item.find("input") is None
        assert item.find("label") is None
        assert item.get("aria-current") is None
        expected_state_classes = {"current", "current-page"}
        if theme == "ulwazi":
            expected_state_classes.add("has-children")
        assert not expected_state_classes.intersection(item.get("class", []))
        caption = item.find("p", recursive=False)
        assert caption is not None
        assert caption.get("class") == ["caption"]
        assert caption.get("role") == "heading"
        caption_text = caption.find("span", recursive=False)
        assert caption_text is not None
        assert caption_text.get("class") == ["caption-text"]


def assert_sidebar_reduces_to_baseline(sidebar, baseline_sidebar):
    """Removing the generated caption items and marker classes reproduces the
    disabled-extension navigation byte for byte."""
    for item in sidebar.select("li.toctree-caption"):
        item.decompose()
    for item in sidebar.select("li.submenu-caption-group-end"):
        item["class"] = [
            name
            for name in item.get("class", [])
            if name != "submenu-caption-group-end"
        ]
        if not item["class"]:
            del item["class"]
    assert str(sidebar) == str(baseline_sidebar)


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_positive_fixture_inserts_captions_without_warnings(builder, tmp_path):
    output, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True
    )
    baseline, _ = build_fixture("positive", builder, tmp_path, enabled=False)

    for docname in POSITIVE_DOCS:
        sidebar = read_sidebar(output, builder, docname)
        alpha = sidebar.find("span", class_="caption-text", string="Alpha")
        assert alpha is not None
        submenu = alpha.find_parent("li").parent
        direct_items = submenu.find_all("li", recursive=False)
        captions = [
            item.get_text(" ", strip=True)
            for item in direct_items
            if "toctree-caption" in item.get("class", [])
        ]
        links = [
            anchor.get_text(" ", strip=True)
            for item in direct_items
            if (anchor := item.find("a", recursive=False)) is not None
        ]

        assert captions == ["Alpha", OMEGA_CAPTION, HIDDEN_CAPTION]
        assert links == [
            "One",
            "Custom two",
            "Three",
            "Child",
            "One",
            "External example",
            "Four",
            "Hidden entry",
        ]
        assert sidebar.find("span", class_="caption-text", string="Empty caption") is None
        child = sidebar.find("span", class_="caption-text", string=CHILD_CAPTION)
        assert child is not None
        child_submenu = child.find_parent("li").parent
        child_items = child_submenu.find_all("li", recursive=False)
        assert [
            anchor.get_text(" ", strip=True)
            for item in child_items
            if (anchor := item.find("a", recursive=False)) is not None
        ] == ["Deep"]
        assert len(sidebar.find_all("span", class_="caption-text", string="Root caption")) == 1
        assert_positive_caption_items(sidebar, "canonical")

        # All original navigation state survives: the article body matches the
        # baseline and removing the generated caption items and marker classes
        # reproduces the disabled-extension navigation byte for byte.
        assert read_article(output, builder, docname) == read_article(
            baseline, builder, docname
        )
        assert_sidebar_reduces_to_baseline(
            sidebar, read_sidebar(baseline, builder, docname)
        )


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_positive_fixture_adds_group_end_markers(builder, tmp_path):
    output, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True
    )

    for docname in POSITIVE_DOCS:
        sidebar = read_sidebar(output, builder, docname)
        alpha = sidebar.find("span", class_="caption-text", string="Alpha")
        assert alpha is not None
        submenu = alpha.find_parent("li").parent
        direct_items = submenu.find_all("li", recursive=False)

        # Find items with the group-end marker
        marked_items = [
            item for item in direct_items
            if "submenu-caption-group-end" in item.get("class", [])
        ]

        # Should have markers for: Alpha (2 entries), Omega (2 entries), Hidden caption (1 entry)
        # The uncaptioned group (3 entries) should NOT have a marker
        # Empty caption group should NOT have a marker
        assert len(marked_items) == 3

        # Verify the marked items are the last items of their groups
        # Alpha group: One, Custom two -> last is "Custom two"
        # Omega group: External example, Four -> last is "Four"
        # Hidden caption group: Hidden entry -> last is "Hidden entry"
        marked_texts = [
            item.find("a", recursive=False).get_text(" ", strip=True)
            for item in marked_items
        ]
        assert marked_texts == ["Custom two", "Four", "Hidden entry"]

        # Verify existing classes are preserved
        for item in marked_items:
            classes = item.get("class", [])
            assert "submenu-caption-group-end" in classes
            # Should still have toctree-l2 class
            assert any(c.startswith("toctree-l") for c in classes)

        # Verify uncaptioned group items don't have markers
        # The uncaptioned group has: Three, Child, One
        # "One" appears twice: first in Alpha group (position 0, not last, no marker)
        # and again in uncaptioned group (position 4, last of group but uncaptioned, no marker)
        one_items = [
            item for item in direct_items
            if (anchor := item.find("a", recursive=False)) is not None
            and anchor.get_text(" ", strip=True) == "One"
        ]
        assert len(one_items) == 2
        for item in one_items:
            assert "submenu-caption-group-end" not in item.get("class", [])

        # Verify other uncaptioned group items
        for item in direct_items:
            anchor = item.find("a", recursive=False)
            if anchor is not None:
                text = anchor.get_text(" ", strip=True)
                if text in ("Three", "Child"):
                    assert "submenu-caption-group-end" not in item.get("class", [])

        # Every group in every navigation list: exactly one marker on the last
        # item of each nonempty captioned group, none anywhere else.
        assert_positive_fixture_groups(sidebar, "canonical")


def read_article(output, builder, docname):
    page = output_file(output, builder, docname)
    soup = BeautifulSoup(page.read_text(), "html.parser")
    article = soup.select_one("article")
    assert article is not None, f"No article found in {page}"
    return str(article)


def read_breadcrumb_map(output, builder):
    page = output_file(output, builder, "search")
    soup = BeautifulSoup(page.read_text(), "html.parser")
    script = next(
        (
            tag.get_text()
            for tag in soup.find_all("script")
            if "window.SEARCH_BREADCRUMB_MAP" in tag.get_text()
        ),
        "",
    )
    match = re.search(
        r"window\.SEARCH_BREADCRUMB_MAP = (\{.*\});", script, re.DOTALL
    )
    assert match is not None, f"No breadcrumb map found in {page}"
    return json.loads(match.group(1))


def assert_ulwazi_caption_group(sidebar, caption, expected_items):
    text = sidebar.find("span", class_="caption-text", string=caption)
    assert text is not None
    item = text.find_parent("li")
    assert item is not None and "toctree-caption" in item.get("class", [])
    submenu = item.parent
    actual_items = []
    for direct in submenu.find_all("li", recursive=False):
        if "toctree-caption" in direct.get("class", []):
            actual_items.append(direct.get_text(" ", strip=True))
            continue
        nav_item = direct.find("div", class_="nav-item", recursive=False)
        if nav_item is None:
            continue
        anchor = nav_item.find("a", recursive=False)
        if anchor is not None:
            actual_items.append(anchor.get_text(" ", strip=True))
    assert actual_items == expected_items


def test_ulwazi_fixture_uses_pinned_stack():
    versions = json.loads(
        subprocess.check_output(
            [
                fixture_python(),
                "-c",
                (
                    "import importlib.metadata as m, json; print(json.dumps({"
                    "'sphinx': m.version('sphinx'), "
                    "'ulwazi': m.version('ulwazi'), "
                    "'sphinx-basic-ng': m.version('sphinx-basic-ng')}))"
                ),
            ],
            text=True,
        )
    )
    assert versions == {
        "sphinx": "7.4.7",
        "ulwazi": "1.0.3",
        "sphinx-basic-ng": "1.0.0b2",
    }


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_ulwazi_positive_fixture_preserves_navigation_body_and_breadcrumbs(
    builder, tmp_path
):
    output, _ = build_fixture(
        "positive",
        builder,
        tmp_path,
        warnings_as_errors=True,
        theme="ulwazi",
    )
    baseline, _ = build_fixture(
        "positive", builder, tmp_path, enabled=False, theme="ulwazi"
    )

    for docname in [
        "index",
        "guide/index",
        "guide/one",
        "guide/child/deep",
        "guide/hidden",
        "sibling/index",
        "sibling/leaf",
        "unrelated",
    ]:
        sidebar = read_sidebar(output, builder, docname, "ulwazi")
        baseline_sidebar = read_sidebar(baseline, builder, docname, "ulwazi")
        assert_ulwazi_caption_group(
            sidebar,
            "Alpha",
            [
                "Alpha",
                "One",
                "Custom two",
                "Three",
                "Child",
                "One",
                OMEGA_CAPTION,
                "External example",
                "Four",
                HIDDEN_CAPTION,
                "Hidden entry",
            ],
        )
        assert_ulwazi_caption_group(
            sidebar, CHILD_CAPTION, [CHILD_CAPTION, "Deep"]
        )
        assert_ulwazi_caption_group(
            sidebar, "Sibling caption", ["Sibling caption", "Sibling leaf"]
        )

        assert (
            sidebar.find("span", class_="caption-text", string="Empty caption") is None
        )
        assert_positive_caption_items(sidebar, "ulwazi")

        root_captions = sidebar.find_all(
            "span", class_="caption-text", string="Root caption"
        )
        assert len(root_captions) == 1
        assert root_captions[0].find_parent("li", class_="toctree-caption") is None
        expected_current_links = 0 if docname == "index" else 1
        assert (
            len(sidebar.select("a[aria-current='page']")) == expected_current_links
        )

        help_panel = sidebar.select_one(".p-help-links")
        assert help_panel is not None
        assert help_panel.find_parent("ul") is None
        assert [
            (link.get_text(" ", strip=True), link.get("href"))
            for link in help_panel.select("a.p-help-links__link")
        ] == [
            ("Ask Ubuntu", "https://askubuntu.com/"),
            ("Ubuntu discourse", "https://discourse.ubuntu.com/"),
        ]

        assert read_article(output, builder, docname) == read_article(
            baseline, builder, docname
        )
        assert_sidebar_reduces_to_baseline(sidebar, baseline_sidebar)

    breadcrumbs = read_breadcrumb_map(output, builder)
    assert breadcrumbs == read_breadcrumb_map(baseline, builder)
    assert [
        item["title"] for item in breadcrumbs["guide/child/deep"]
    ] == ["Guide", "Child"]
    assert [item["title"] for item in breadcrumbs["sibling/leaf"]] == ["Sibling"]
    assert [item["title"] for item in breadcrumbs["guide/hidden"]] == ["Guide"]


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_ulwazi_positive_fixture_adds_group_end_markers(builder, tmp_path):
    output, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True, theme="ulwazi"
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
        sidebar = read_sidebar(output, builder, docname, "ulwazi")
        alpha = sidebar.find("span", class_="caption-text", string="Alpha")
        assert alpha is not None
        submenu = alpha.find_parent("li").parent
        direct_items = submenu.find_all("li", recursive=False)

        # Find items with the group-end marker
        marked_items = [
            item for item in direct_items
            if "submenu-caption-group-end" in item.get("class", [])
        ]

        # Should have markers for: Alpha (2 entries), Omega (2 entries), Hidden caption (1 entry)
        assert len(marked_items) == 3

        # Verify existing classes are preserved (Ulwazi uses p-side-navigation__item)
        for item in marked_items:
            classes = item.get("class", [])
            assert "submenu-caption-group-end" in classes
            assert "p-side-navigation__item" in classes

        # Every group in every navigation list: exactly one marker on the last
        # item of each nonempty captioned group, none anywhere else.
        assert_positive_fixture_groups(sidebar, "ulwazi")


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_repeated_caption_text_is_not_deduplicated(builder, theme, tmp_path):
    output, _ = build_fixture(
        "repeated", builder, tmp_path, warnings_as_errors=True, theme=theme
    )

    for docname in ["index", "guide/index", "guide/one", "guide/two", "unrelated"]:
        sidebar = read_sidebar(output, builder, docname, theme)
        assert_group_end_markers(
            sidebar,
            "Shared caption",
            theme,
            [("Shared caption", ["One"]), ("Shared caption", ["Two"])],
        )
        assert (
            len(
                sidebar.find_all(
                    "span", class_="caption-text", string="Shared caption"
                )
            )
            == 2
        )


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_mismatched_entry_count_warns_and_leaves_navigation_unchanged(
    builder, theme, tmp_path
):
    output, result = build_fixture(
        "mismatched", builder, tmp_path, mode="remove", theme=theme
    )
    baseline, _ = build_fixture(
        "mismatched", builder, tmp_path, enabled=False, mode="remove", theme=theme
    )
    no_css, _ = build_fixture(
        "mismatched", builder, tmp_path, mode="remove", theme=theme, css=False
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "expected 5 direct navigation entries, found 4" in warning
    assert "left unchanged" in warning
    assert "[subdivided_toctree.alignment]" in warning
    assert_navigation_unchanged(output, baseline, builder, theme)
    # Without the bundled stylesheet the entire build is byte-for-byte
    # identical to the disabled-extension baseline.
    assert_output_byte_identical(no_css, baseline)


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_missing_direct_list_warns_and_leaves_navigation_unchanged(
    builder, theme, tmp_path
):
    output, result = build_fixture(
        "mismatched", builder, tmp_path, mode="remove-list", theme=theme
    )
    baseline, _ = build_fixture(
        "mismatched",
        builder,
        tmp_path,
        enabled=False,
        mode="remove-list",
        theme=theme,
    )
    no_css, _ = build_fixture(
        "mismatched", builder, tmp_path, mode="remove-list", theme=theme, css=False
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "nonempty source entries but no direct navigation list" in warning
    assert "left unchanged" in warning
    assert "[subdivided_toctree.alignment]" in warning
    assert_navigation_unchanged(output, baseline, builder, theme)
    assert_output_byte_identical(no_css, baseline)


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_ambiguous_navigation_warns_and_leaves_every_occurrence_unchanged(
    builder, theme, tmp_path
):
    output, result = build_fixture("ambiguous", builder, tmp_path, theme=theme)
    baseline, _ = build_fixture(
        "ambiguous", builder, tmp_path, enabled=False, theme=theme
    )
    no_css, _ = build_fixture(
        "ambiguous", builder, tmp_path, theme=theme, css=False
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "ambiguous navigation inclusion" in warning
    assert "2 matching items" in warning
    assert "left unchanged" in warning
    assert "[subdivided_toctree.ambiguous]" in warning
    assert_navigation_unchanged(output, baseline, builder, theme)
    assert_output_byte_identical(no_css, baseline)


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
def test_latex_output_unchanged_and_bundled_css_absent(theme, tmp_path):
    """Enabling the extension does not alter LaTeX document output.

    The bundled stylesheet is an HTML-only convenience: even with the CSS
    config left at its default, LaTeX builds stay warning-free under ``-W``,
    neither copy any stylesheet (bundled or otherwise) nor reference one.
    """
    output, _ = build_fixture(
        "positive", "latex", tmp_path, warnings_as_errors=True, theme=theme
    )
    baseline, _ = build_fixture(
        "positive", "latex", tmp_path, enabled=False, theme=theme
    )

    assert_output_byte_identical(output, baseline)
    assert list(output.rglob("*.css")) == []


@pytest.mark.parametrize("theme", ["canonical", "ulwazi"])
@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_mismatched_entry_warns_and_leaves_navigation_unchanged(
    builder, theme, tmp_path
):
    output, result = build_fixture(
        "mismatched", builder, tmp_path, mode="rewrite", theme=theme
    )
    baseline, _ = build_fixture(
        "mismatched", builder, tmp_path, enabled=False, mode="rewrite", theme=theme
    )
    no_css, _ = build_fixture(
        "mismatched", builder, tmp_path, mode="rewrite", theme=theme, css=False
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "entry mismatch at position 2" in warning
    assert "guide/two" in warning
    assert "unexpected" in warning
    assert "left unchanged" in warning
    assert "[subdivided_toctree.alignment]" in warning
    assert_navigation_unchanged(output, baseline, builder, theme)
    assert_output_byte_identical(no_css, baseline)
