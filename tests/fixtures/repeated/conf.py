import os

project = "Repeated submenu captions fixture"
root_doc = "index"
source_suffix = {".md": "markdown"}
use_ulwazi = os.environ.get("SUBMENU_CAPTIONS_THEME") == "ulwazi"
extensions = ["myst_parser", "ulwazi" if use_ulwazi else "canonical_sphinx"]
if os.environ.get("DISABLE_SUBMENU_CAPTIONS") != "1":
    extensions.append("sphinx_subdivided_toctree")

html_theme = "ulwazi" if use_ulwazi else "canonical_sphinx_theme"
if use_ulwazi:
    notfound_enabled = False
    html_context = {
        "help_links": {
            "title": "Get help",
            "links": [
                {"text": "Ask Ubuntu", "url": "https://askubuntu.com/"},
                {"text": "Ubuntu discourse", "url": "https://discourse.ubuntu.com/"},
            ],
        }
    }
if (
    os.environ.get("DISABLE_SUBDIVIDED_TOCTREE_CSS") == "1"
    and "sphinx_subdivided_toctree" in extensions
):
    subdivided_toctree_css = False
suppress_warnings = ["git.subprocess_error"]
