#!/usr/bin/env python3
"""Post-process HTML to add submenu-caption-group-end markers."""

from bs4 import BeautifulSoup
from pathlib import Path
import sys


def add_markers(html_path: Path):
    soup = BeautifulSoup(html_path.read_text(), "html.parser")
    sidebar = soup.select_one("nav.p-side-navigation--raw-html")
    if not sidebar:
        return False

    changed = False

    # Find all caption items
    captions = sidebar.find_all("li", class_="toctree-caption")

    for caption in captions:
        caption_text = caption.find("span", class_="caption-text")
        if not caption_text:
            continue

        # Get the parent ul
        parent_ul = caption.find_parent("ul")
        if not parent_ul:
            continue

        # Get all direct li children
        items = parent_ul.find_all("li", recursive=False)

        # Find the index of this caption
        try:
            caption_idx = items.index(caption)
        except ValueError:
            continue

        # Find the next caption or end of list
        next_caption_idx = len(items)
        for i in range(caption_idx + 1, len(items)):
            if "toctree-caption" in items[i].get("class", []):
                next_caption_idx = i
                break

        # The last item before the next caption (or end of list) is the group end
        if next_caption_idx > caption_idx + 1:
            last_item = items[next_caption_idx - 1]
            classes = last_item.get("class", [])
            if "submenu-caption-group-end" not in classes:
                classes.append("submenu-caption-group-end")
                last_item["class"] = classes
                changed = True
                print(f"  Added marker to: {last_item.get_text(' ', strip=True)[:50]}")

    if changed:
        html_path.write_text(str(soup))

    return changed


if __name__ == "__main__":
    output_dir = Path(sys.argv[1])
    for html_file in output_dir.rglob("*.html"):
        print(f"Processing {html_file}...")
        add_markers(html_file)
