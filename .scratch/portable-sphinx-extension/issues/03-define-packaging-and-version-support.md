# Which packaging and version-support contract should the extension adopt?

Type: research
Status: resolved
Blocked by:

## Question

Using primary packaging and Sphinx sources, recommend the initial installable package layout, build metadata, runtime dependencies, Python/Sphinx version ranges, package-data handling for CSS, and test/CI matrix for `sphinx-subdivided-toctree`. The public import is `sphinx_subdivided_toctree`; the only public configuration is `subdivided_toctree_css = True`. The package must install through a pinned `git+https` requirement on Read the Docs and support the validated Canonical/Furo and Ulwazi fixtures without claiming arbitrary theme compatibility.

Inspect the existing local environment and fixture requirements. Distinguish runtime requirements from theme/test extras, avoid unnecessary exact pins, and ensure source and wheel distributions include license, notices, documentation, and CSS as appropriate. Identify any name availability or metadata issue. Record a concrete recommendation with primary-source citations; do not implement the package.

## Answer

Adopt a `src`-layout, `pyproject.toml`-only package using the setuptools backend (`setuptools>=77.0.3`), with distribution name `sphinx-subdivided-toctree` and a single import package `sphinx_subdivided_toctree`. Ship the CSS as package data via `[tool.setuptools.package-data]` (`static/*.css`), and include `LICENSE` (GPL-3.0-only), `NOTICE`, and `README.md` through `license-files`/`readme`.

Declare only two runtime dependencies — `sphinx>=7.1,<10` and `beautifulsoup4>=4.12` — with `requires-python = ">=3.10"`. Put `pytest`, `myst-parser`, `canonical-sphinx`, `furo`, `ulwazi`, and `sphinx-basic-ng` in an optional `test` extra; the runtime module imports only Sphinx and Beautiful Soup. Use these ranges as practical metadata, but document only the versions actually validated against the Canonical/Furo and Ulwazi fixtures (locally: Python 3.14.4, Sphinx 7.4.7, beautifulsoup4 4.15.0). The Ulwazi leg effectively needs Python >=3.11.5.

Register the single public config `subdivided_toctree_css` (Boolean, default `True`, rebuild `"html"`). Inject the bundled stylesheet with the `config-inited` + `app.add_css_file()` pattern (append the package's absolute `static/` path to `config.html_static_path`), because `add_static_dir()` only exists in Sphinx 9.1+ and is absent from the validated 7.4.7. No arbitrary-theme compatibility is claimed.

The PyPI name `sphinx-subdivided-toctree` returned HTTP 404 (available) on 2026-12-02; this is verified as of that date but is not a reservation, and PyPI publication remains out of scope. The pinned `git+https` requirement must target a commit containing this `pyproject.toml` (the current public commit has none).

Exact CSS rules, divider selectors, and browser-validation gates are deferred to ticket 04. Evidence: [packaging and version-support research](../research/03-packaging-and-version-support.md).
