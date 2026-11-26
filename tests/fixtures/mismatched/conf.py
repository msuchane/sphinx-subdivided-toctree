import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "docs" / "_ext"))

project = "Mismatched submenu captions fixture"
root_doc = "index"
source_suffix = {".md": "markdown"}
use_ulwazi = os.environ.get("SUBMENU_CAPTIONS_THEME") == "ulwazi"
extensions = [
    "myst_parser",
    "ulwazi" if use_ulwazi else "canonical_sphinx",
    "navigation_filter",
]
if os.environ.get("DISABLE_SUBMENU_CAPTIONS") != "1":
    extensions.append("submenu_captions")

html_theme = "ulwazi" if use_ulwazi else "canonical_sphinx_theme"
if use_ulwazi:
    notfound_enabled = False
suppress_warnings = ["git.subprocess_error"]
