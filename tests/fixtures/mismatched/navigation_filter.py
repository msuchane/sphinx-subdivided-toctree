"""Fixture-only navigation transformation applied before submenu captions."""

import os
from functools import wraps

from bs4 import BeautifulSoup


def _filter_navigation(app, pagename, templatename, context, doctree):
    original = context.get("toctree")
    if not callable(original):
        return

    @wraps(original)
    def filtered_toctree(*args, **kwargs):
        fragment = original(*args, **kwargs)
        if kwargs.get("titles_only") is not True:
            return fragment

        mode = os.environ.get("NAVIGATION_FILTER_MODE", "remove")
        soup = BeautifulSoup(fragment, "html.parser")
        for item in soup.find_all("li"):
            anchor = item.find("a", recursive=False)
            if anchor is None:
                continue
            if anchor.get_text() == "Custom two":
                if mode == "remove":
                    item.decompose()
                elif mode == "rewrite":
                    anchor["href"] = "unexpected"
            if anchor.get_text() == "Guide" and mode == "remove-list":
                submenu = item.find("ul", recursive=False)
                if submenu is not None:
                    submenu.decompose()
        return str(soup)

    context["toctree"] = filtered_toctree


def setup(app):
    app.connect("html-page-context", _filter_navigation, priority=350)
