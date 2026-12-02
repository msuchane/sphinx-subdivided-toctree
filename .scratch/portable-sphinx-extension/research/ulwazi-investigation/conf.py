import os
import sys
from pathlib import Path

# Add the prototype extension and the original extension
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "_ext"))

project = "Positive submenu captions fixture - Prototype"
root_doc = "index"
source_suffix = {".md": "markdown"}
extensions = ["myst_parser", "ulwazi", "submenu_captions", "prototype_divider"]

html_theme = "ulwazi"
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
suppress_warnings = ["git.subprocess_error"]

# Add prototype CSS
html_css_files = ["prototype-divider.css"]
