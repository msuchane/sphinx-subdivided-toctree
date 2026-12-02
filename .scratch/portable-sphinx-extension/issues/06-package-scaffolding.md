# 01: Package scaffolding: metadata, license, and `src` layout

**What to build:** A valid `pyproject.toml`-only setuptools project with `src/sphinx_subdivided_toctree/` package skeleton, `LICENSE` (GPLv3), `NOTICE`, `README.md`, and correct dependency declarations. `pip install -e .` succeeds and `import sphinx_subdivided_toctree` works (even if `setup()` is a stub).

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [x] `pyproject.toml` declares setuptools>=77.0.3 backend, version 0.1.0, `license = "GPL-3.0-only"`, `requires-python = ">=3.10"`, runtime deps `sphinx>=7.1,<10` and `beautifulsoup4>=4.12`
- [x] Test/development extras include pytest, MyST, themes, and browser tooling (not runtime deps)
- [x] `static/*.css` is declared as setuptools package data
- [x] `LICENSE` contains GPLv3 text
- [x] `NOTICE` records provenance: originated as part of this extension effort, temporarily exercised in `unified-ubuntu-documentation` as a testing site, consolidated/relicensed under GPL-3.0-only with source references and dated modification notices; preserves applicable attribution and BY-SA provenance
- [x] `README.md` exists (content can be minimal; full docs are ticket 08)
- [x] `src/sphinx_subdivided_toctree/__init__.py` exists with at least a stub `setup()`
- [x] `src/sphinx_subdivided_toctree/static/` directory exists
- [x] `pip install -e .` succeeds and `import sphinx_subdivided_toctree` works
- [x] `LICENSE`, `NOTICE`, and `README.md` are included in distributions
