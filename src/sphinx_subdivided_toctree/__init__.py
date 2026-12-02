"""Native nested toctree captions and group dividers for Sphinx HTML sidebars."""

from __future__ import annotations

from dataclasses import dataclass
from functools import wraps
from pathlib import Path
from typing import TYPE_CHECKING, Any

from bs4 import BeautifulSoup
from sphinx import addnodes
from sphinx.util import logging

if TYPE_CHECKING:
    from sphinx.application import Sphinx
    from sphinx.config import Config

__version__ = "0.1.0"

logger = logging.getLogger(__name__)

_STATIC_DIR = Path(__file__).parent / "static"
_CSS_FILENAME = "subdivided_toctree.css"


def _on_config_inited(app: Sphinx, config: Config) -> None:
    if not config.subdivided_toctree_css:
        return
    config.html_static_path.append(str(_STATIC_DIR))
    app.add_css_file(_CSS_FILENAME)


@dataclass(frozen=True)
class EntryKey:
    target: str
    external: bool


@dataclass(frozen=True)
class SourceGroup:
    ordinal: int
    caption: str | None
    hidden: bool
    entries: tuple[EntryKey, ...]


def _source_groups(app: Sphinx, docname: str, includehidden: bool) -> list[SourceGroup]:
    groups = []
    toc = app.env.tocs.get(docname)
    toctrees = toc.findall(addnodes.toctree) if toc is not None else ()
    for ordinal, toctree in enumerate(toctrees):
        hidden = bool(toctree.get("hidden", False))
        if hidden and not includehidden:
            continue
        internal = set(toctree.get("includefiles", []))
        entries = tuple(
            EntryKey(target, target not in internal)
            for _title, target in toctree.get("entries", [])
        )
        groups.append(
            SourceGroup(ordinal, toctree.get("caption"), hidden, entries)
        )
    return groups


def _caption_item(soup: BeautifulSoup, caption: str):
    item = soup.new_tag("li", attrs={"class": "toctree-caption"})
    paragraph = soup.new_tag("p", attrs={"class": "caption", "role": "heading"})
    text = soup.new_tag("span", attrs={"class": "caption-text"})
    text.string = caption
    paragraph.append(text)
    item.append(paragraph)
    return item


def _add_captions(
    app: Sphinx, pagename: str, fragment: str, includehidden: bool
) -> str:
    soup = BeautifulSoup(fragment, "html.parser")
    changed = False

    for docname in app.env.tocs:
        if docname == app.config.root_doc:
            continue
        groups = _source_groups(app, docname, includehidden)
        if not any(group.caption and group.entries for group in groups):
            continue

        expected_href = app.builder.get_relative_uri(pagename, docname) or "#"
        matches = []
        for item in soup.find_all("li"):
            anchor = item.find("a", recursive=False)
            if (
                anchor is not None
                and "internal" in anchor.get("class", [])
                and anchor.get("href") == expected_href
            ):
                matches.append(item)
        if not matches:
            continue
        if len(matches) > 1:
            logger.warning(
                "submenu captions for %r left unchanged: ambiguous navigation "
                "inclusion with %d matching items; expected exactly one; "
                "remove duplicate inclusions of this captioned index",
                docname,
                len(matches),
                type="subdivided_toctree",
                subtype="ambiguous",
            )
            continue

        submenu = matches[0].find("ul", recursive=False)
        if submenu is None:
            logger.warning(
                "submenu captions for %r left unchanged: nonempty source "
                "entries but no direct navigation list; restore the submenu "
                "or remove the unsupported navigation transformation",
                docname,
                type="subdivided_toctree",
                subtype="alignment",
            )
            continue
        items = submenu.find_all("li", recursive=False)
        source_entries = [entry for group in groups for entry in group.entries]
        if len(items) != len(source_entries):
            logger.warning(
                "submenu captions for %r left unchanged: expected %d direct "
                "navigation entries, found %d; align the rendered navigation "
                "with the source toctrees",
                docname,
                len(source_entries),
                len(items),
                type="subdivided_toctree",
                subtype="alignment",
            )
            continue

        mismatch = None
        for position, (entry, item) in enumerate(
            zip(source_entries, items, strict=True), start=1
        ):
            expected = (
                entry.target
                if entry.external
                else app.builder.get_relative_uri(pagename, entry.target) or "#"
            )
            anchor = item.find("a", recursive=False)
            actual = anchor.get("href") if anchor is not None else None
            if actual != expected:
                mismatch = (position, expected, actual)
                break
        if mismatch is not None:
            position, expected, actual = mismatch
            logger.warning(
                "submenu captions for %r left unchanged: entry mismatch at "
                "position %d: expected %r, found %r; align the rendered "
                "navigation with the source toctrees",
                docname,
                position,
                expected,
                actual,
                type="subdivided_toctree",
                subtype="alignment",
            )
            continue

        # Alignment succeeded. Add group-end markers before inserting captions.
        offset = 0
        for group in groups:
            if group.caption and group.entries:
                last_item = items[offset + len(group.entries) - 1]
                existing_classes = last_item.get("class", [])
                if "submenu-caption-group-end" not in existing_classes:
                    last_item["class"] = existing_classes + ["submenu-caption-group-end"]
            offset += len(group.entries)

        # Insert captions.
        offset = 0
        for group in groups:
            if group.caption and group.entries:
                items[offset].insert_before(_caption_item(soup, group.caption))
                changed = True
            offset += len(group.entries)

    return str(soup) if changed else fragment


def _on_html_page_context(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, Any],
    doctree: Any,
) -> None:
    original = context.get("toctree")
    if not callable(original):
        return

    @wraps(original)
    def wrapped_toctree(*args: Any, **kwargs: Any) -> str:
        # Public positional order: collapse, maxdepth, titles_only, includehidden.
        titles_only = kwargs.get(
            "titles_only", args[2] if len(args) > 2 else False
        )
        if titles_only is not True:
            return original(*args, **kwargs)
        fragment = original(*args, **kwargs)
        includehidden = kwargs.get(
            "includehidden", args[3] if len(args) > 3 else False
        )
        return _add_captions(
            app,
            pagename,
            fragment,
            includehidden=bool(includehidden),
        )

    context["toctree"] = wrapped_toctree


def setup(app: Sphinx) -> dict[str, Any]:
    """Register the extension with Sphinx."""
    app.add_config_value("subdivided_toctree_css", True, "html")
    app.connect("config-inited", _on_config_inited)
    app.connect("html-page-context", _on_html_page_context, priority=400)
    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
