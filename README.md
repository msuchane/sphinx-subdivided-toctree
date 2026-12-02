# sphinx-subdivided-toctree

Native nested toctree captions and group dividers for Sphinx HTML sidebars.

This Sphinx extension renders native, non-root toctree `:caption:` labels as
caption groups inside the left global navigation, and marks the end of each
captioned group with a structural class so themes can draw group-ending
dividers. It ships bundled CSS for the Canonical/Furo and Ulwazi themes.

> **Status:** early development. The package scaffolding is in place; the
> core behavior, bundled CSS, tests, and documentation are being added.

## Installation

Install directly from GitHub, pinned to a full commit hash:

```text
sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@<FULL_40_HEX_COMMIT_SHA>
```

For development, clone the repository and run:

```console
pip install -e .
```

## Usage

Activate the extension in your Sphinx `conf.py`:

```python
extensions = ["sphinx_subdivided_toctree"]
```

The bundled stylesheet is enabled by default. To opt out of the bundled CSS
while keeping caption insertion, warnings, and structural classes:

```python
subdivided_toctree_css = False
```

Full documentation, including supported caption/group behavior, fail-closed
warnings, and theme/builder compatibility, is added by the documentation
ticket.

## Compatibility

The package metadata allows Python 3.10 or newer and Sphinx `>=7.1,<10`, but
that range is not a claim that every combination is supported. Only cells
with a successful local run are listed here; additional CI cells remain
unlisted until they pass:

| Python | Sphinx | MyST | Theme stack | HTML builders |
| --- | --- | --- | --- | --- |
| 3.14.4 | 7.1.2 | 4.0.1 | Canonical/Furo | `html`, `dirhtml` (warning-free builds) |
| 3.14.4 | 7.4.7 | 4.0.1 | Canonical/Furo and Ulwazi | `html`, `dirhtml` (full fixture suite) |
| 3.14.4 | 9.2.0 | 5.2.0 | Canonical/Furo and Ulwazi | `html`, `dirhtml` (fixture suite) |

Ulwazi requires Python 3.11.5 or newer, so it is not included in the Python
3.10 CI cell. MyST 4.0.1 is limited to Sphinx `<9`; the Sphinx 9 cell therefore
uses the compatible MyST 5.2.0 release. The Sphinx 9 run deselects only the
test that asserts the deliberately pinned Sphinx 7.4.7 Ulwazi stack.

No compatibility with arbitrary themes or toctree-transforming extensions is
claimed.

## License

GPL-3.0-only. See `LICENSE` for the full text and `NOTICE` for provenance,
attribution, and modification notices.
