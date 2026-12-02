"""Native nested toctree captions and group dividers for Sphinx HTML sidebars."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sphinx.application import Sphinx

__version__ = "0.1.0"


def setup(app: Sphinx) -> dict[str, object]:
    """Register the extension with Sphinx.

    The full implementation is added by the core-extension ticket; this stub
    establishes the importable package and the Sphinx extension entry point.
    """
    return {"version": __version__}
