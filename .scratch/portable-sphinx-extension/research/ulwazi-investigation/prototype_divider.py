"""Prototype: Add submenu-caption-group-end marker and divider CSS for Ulwazi.

This is a throwaway prototype for Wayfinder planning. Do not commit.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Add the extension to the path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "_ext"))

from bs4 import BeautifulSoup
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)


def _add_group_end_markers(app: Sphinx, pagename: str, fragment: str) -> str:
    """Add submenu-caption-group-end class to the last item of each captioned group."""
    soup = BeautifulSoup(fragment, "html.parser")
    changed = False

    print(f"DEBUG: Processing pagename={pagename}")
    print(f"DEBUG: app.env.tocs keys: {list(app.env.tocs.keys())}")

    for docname in app.env.tocs:
        if docname == app.config.root_doc:
            continue

        toc = app.env.tocs.get(docname)
        toctrees = toc.findall(addnodes.toctree) if toc is not None else ()

        # Build list of (caption, entry_count) for each group
        groups = []
        for toctree in toctrees:
            hidden = bool(toctree.get("hidden", False))
            if hidden:
                continue
            caption = toctree.get("caption")
            entries = toctree.get("entries", [])
            if caption and entries:
                groups.append((caption, len(entries)))

        if not groups:
            continue

        expected_href = app.builder.get_relative_uri(pagename, docname) or "#"
        print(f"DEBUG: docname={docname}, expected_href={expected_href}")
        matches = []
        for item in soup.find_all("li"):
            # Ulwazi structure: li > div.nav-item > a
            nav_item = item.find("div", class_="nav-item", recursive=False)
            if nav_item:
                anchor = nav_item.find("a", recursive=False)
            else:
                anchor = item.find("a", recursive=False)
            if (
                anchor is not None
                and "internal" in anchor.get("class", [])
                and anchor.get("href") == expected_href
            ):
                matches.append(item)
        print(f"DEBUG: Found {len(matches)} matches for {docname}")
        if not matches:
            continue
        if len(matches) > 1:
            continue

        submenu = matches[0].find("ul", recursive=False)
        if submenu is None:
            continue

        items = submenu.find_all("li", recursive=False)

        # Find caption items and mark the last entry of each group
        offset = 0
        for caption, entry_count in groups:
            # Find the caption item
            caption_item = None
            for i, item in enumerate(items):
                if "toctree-caption" in item.get("class", []):
                    caption_text = item.find("span", class_="caption-text")
                    if caption_text and caption_text.get_text() == caption:
                        caption_item = item
                        caption_idx = i
                        break

            if caption_item is None:
                continue

            # The last entry of this group is at caption_idx + entry_count
            last_entry_idx = caption_idx + entry_count
            if last_entry_idx < len(items):
                last_item = items[last_entry_idx]
                classes = last_item.get("class", [])
                if "submenu-caption-group-end" not in classes:
                    classes.append("submenu-caption-group-end")
                    last_item["class"] = classes
                    changed = True

    return str(soup) if changed else fragment


def _on_html_page_context(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict,
    doctree,
) -> None:
    original = context.get("toctree")
    if not callable(original):
        return

    def wrapped_toctree(*args, **kwargs):
        fragment = original(*args, **kwargs)
        return _add_group_end_markers(app, pagename, fragment)

    context["toctree"] = wrapped_toctree


def setup(app: Sphinx) -> dict:
    app.connect("html-page-context", _on_html_page_context, priority=500)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
