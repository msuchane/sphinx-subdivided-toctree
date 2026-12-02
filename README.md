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

## License

GPL-3.0-only. See `LICENSE` for the full text and `NOTICE` for provenance,
attribution, and modification notices.
