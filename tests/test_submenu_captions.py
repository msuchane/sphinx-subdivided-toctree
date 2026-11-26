import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

FIXTURES = Path(__file__).parent / "fixtures"
SPHINX_BUILD = os.environ.get("SPHINX_BUILD", "sphinx-build")


def build_fixture(
    fixture,
    builder,
    output_root,
    *,
    warnings_as_errors=False,
    enabled=True,
    mode=None,
):
    variant = f"-{mode}" if mode else ""
    output = output_root / (
        f"{fixture}-{builder}-{'enabled' if enabled else 'baseline'}{variant}"
    )
    command = [SPHINX_BUILD, "-b", builder]
    if warnings_as_errors:
        command.append("-W")
    command.extend([str(FIXTURES / fixture), str(output)])
    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    if not enabled:
        env["DISABLE_SUBMENU_CAPTIONS"] = "1"
    if mode is not None:
        env["NAVIGATION_FILTER_MODE"] = mode
    package_parent = output_root / "isolated-packages"
    canonical_package = package_parent / "canonical_sphinx"
    if not canonical_package.exists():
        sibling_python = Path(SPHINX_BUILD).with_name("python")
        interpreter = str(sibling_python) if sibling_python.is_file() else sys.executable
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


def read_sidebar(output, builder, docname):
    page = output_file(output, builder, docname)
    soup = BeautifulSoup(page.read_text(), "html.parser")
    sidebar = soup.select_one(".sidebar-tree")
    assert sidebar is not None, f"No sidebar found in {page}"
    return sidebar


def assert_navigation_unchanged(output, baseline, builder):
    for docname in ["index", "guide/index", "guide/one", "unrelated"]:
        assert str(read_sidebar(output, builder, docname)) == str(
            read_sidebar(baseline, builder, docname)
        )


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_positive_fixture_inserts_captions_without_warnings(builder, tmp_path):
    output, _ = build_fixture(
        "positive", builder, tmp_path, warnings_as_errors=True
    )

    for docname in [
        "index",
        "guide/index",
        "guide/one",
        "guide/child/deep",
        "unrelated",
    ]:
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

        assert captions == ["Alpha", "Omega"]
        assert links == [
            "One",
            "Custom two",
            "Three",
            "Child",
            "External example",
            "Four",
        ]
        child = sidebar.find("span", class_="caption-text", string="Child caption")
        assert child is not None
        child_submenu = child.find_parent("li").parent
        child_items = child_submenu.find_all("li", recursive=False)
        assert [
            anchor.get_text(" ", strip=True)
            for item in child_items
            if (anchor := item.find("a", recursive=False)) is not None
        ] == ["Deep"]
        assert len(sidebar.find_all("span", class_="caption-text", string="Root caption")) == 1
        for item in direct_items:
            if "toctree-caption" in item.get("class", []):
                assert item.find("a") is None
                assert item.find("ul") is None


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_mismatched_entry_count_warns_and_leaves_navigation_unchanged(
    builder, tmp_path
):
    output, result = build_fixture("mismatched", builder, tmp_path, mode="remove")
    baseline, _ = build_fixture(
        "mismatched", builder, tmp_path, enabled=False, mode="remove"
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "expected 5 direct navigation entries, found 4" in warning
    assert "left unchanged" in warning
    assert_navigation_unchanged(output, baseline, builder)


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_missing_direct_list_warns_and_leaves_navigation_unchanged(builder, tmp_path):
    output, result = build_fixture(
        "mismatched", builder, tmp_path, mode="remove-list"
    )
    baseline, _ = build_fixture(
        "mismatched", builder, tmp_path, enabled=False, mode="remove-list"
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "nonempty source entries but no direct navigation list" in warning
    assert "left unchanged" in warning
    assert_navigation_unchanged(output, baseline, builder)


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_ambiguous_navigation_warns_and_leaves_every_occurrence_unchanged(
    builder, tmp_path
):
    output, result = build_fixture("ambiguous", builder, tmp_path)
    baseline, _ = build_fixture("ambiguous", builder, tmp_path, enabled=False)

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "ambiguous navigation inclusion" in warning
    assert "2 matching items" in warning
    assert "left unchanged" in warning
    assert_navigation_unchanged(output, baseline, builder)


@pytest.mark.parametrize("builder", ["html", "dirhtml"])
def test_mismatched_entry_warns_and_leaves_navigation_unchanged(builder, tmp_path):
    output, result = build_fixture("mismatched", builder, tmp_path, mode="rewrite")
    baseline, _ = build_fixture(
        "mismatched", builder, tmp_path, enabled=False, mode="rewrite"
    )

    warning = result.stdout + result.stderr
    assert "guide/index" in warning
    assert "entry mismatch at position 2" in warning
    assert "guide/two" in warning
    assert "unexpected" in warning
    assert "left unchanged" in warning
    assert_navigation_unchanged(output, baseline, builder)
