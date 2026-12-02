# Which packaging and version-support contract should the extension adopt?

Date: 2026-12-02
Ticket: [`03-define-packaging-and-version-support.md`](../issues/03-define-packaging-and-version-support.md)

## Conclusion

**Package `sphinx-subdivided-toctree` as a small `src`-layout, `pyproject.toml`-only project using the setuptools backend, with a single import package `sphinx_subdivided_toctree` that ships its CSS as package data.** Declare only two runtime dependencies — `sphinx` and `beautifulsoup4` — and keep themes, MyST, and pytest in an optional `test` extra. Use a practical metadata range (`requires-python = ">=3.10"`, `sphinx>=7.1,<10`, `beautifulsoup4>=4.12`) but document only the versions actually validated against the Canonical/Furo and Ulwazi fixtures. Register the one public config value `subdivided_toctree_css` (Boolean, default `True`) and inject the bundled stylesheet through the `config-inited` + `add_css_file` pattern, because the newer `add_static_dir()` helper does not exist in the validated Sphinx 7.4.7. The PyPI name is available as of this writing. No arbitrary-theme compatibility is claimed.

This is a packaging/specification recommendation only; no package was implemented.

## 1. Inspected local environment and what it implies

The extension repository currently holds the implementation as a path-injected local module, not an installable package: `docs/conf.py` does `sys.path.insert(0, ... / "_ext")` and lists `extensions = ["submenu_captions"]`, and the test fixtures do the same via `parents[3] / "docs" / "_ext"`.[^local-conf][^fixture-conf] There is no `pyproject.toml`, `setup.py`, or `setup.cfg` at the public commit, confirming the packaging metadata must be created.[^ticket01]

The runtime module `docs/_ext/submenu_captions.py` imports only `bs4.BeautifulSoup` and `sphinx` (`addnodes`, `application.Sphinx`, `util.logging`). It does **not** import `canonical_sphinx`, `ulwazi`, `furo`, `myst_parser`, or `pytest`; those appear only in the test fixtures and test driver.[^local-impl][^fixture-conf][^local-tests] This is the evidence for keeping the runtime dependency set to exactly Sphinx + Beautiful Soup.

Inspected installed versions and their own declared constraints (read from the virtual environment's distribution metadata):[^env]

| Component | Installed | `Requires-Python` | Relevant requirement |
| --- | --- | --- | --- |
| Python | 3.14.4 | — | only interpreter present locally (`/usr/bin/python3.14`) |
| Sphinx | 7.4.7 | `>=3.9` | — |
| beautifulsoup4 | 4.15.0 | `>=3.7.0` | — |
| canonical-sphinx | 0.7.1 | `>=3.10` | `Sphinx >=7.1.2` |
| Furo | 2025.12.19 | `>=3.8` | `sphinx >=7.0,<10.0`; `sphinx-basic-ng>=1.0.0.beta2` |
| Ulwazi | 1.0.3 | `>=3.11.5` | `sphinx`; `sphinx-basic-ng`; `sphinxcontrib-jquery>=4.1`; `sphinx-notfound-page~=1.1` |
| sphinx-basic-ng | 1.0.0b2 | `>=3.7` | `sphinx >=4.0` |
| myst-parser | 4.0.1 | `>=3.10` | `sphinx >=7,<9` |
| pytest | 9.2.0 | `>=3.10` | — |

Consequences for the support contract:

- **Python floor.** The extension's own code uses only `from __future__ import annotations`, dataclasses, and `zip(..., strict=True)` (Python 3.10+).[^local-impl] The binding constraint is the *test* stack: Ulwazi needs `>=3.11.5` and canonical-sphinx/myst-parser need `>=3.10`. A metadata floor of `requires-python = ">=3.10"` is therefore the practical minimum that lets the full validated fixture matrix install; the Ulwazi leg of the matrix effectively requires 3.11.5+. Only Python 3.14.4 is installed locally, so local runs exercise 3.14 only.[^env]
- **Sphinx range.** canonical-sphinx needs `>=7.1.2`, Furo allows `>=7.0,<10.0`, myst-parser 4.0.1 pins `>=7,<9`. The intersection that satisfies every validated fixture is `>=7.1.2,<9`. Because the extension itself only uses long-stable APIs (`html-page-context`, `add_config_value`, `add_css_file`, `config-inited`), a slightly wider declared range `sphinx>=7.1,<10` is reasonable metadata, but the *documented/tested* claim must be limited to what the fixtures prove (7.4.7 locally).[^env][^appapi]
- **Beautiful Soup.** The module uses `BeautifulSoup`, `new_tag`, `find_all`, `insert_before`, and `str(soup)` — stable across the 4.x line. `beautifulsoup4>=4.12` is a safe practical floor; 4.15.0 is the tested version.[^local-impl][^env]

## 2. Recommended package layout and build metadata

Use a `src` layout with a single package and a `static/` data directory. PyPA's packaging tutorial recommends `pyproject.toml` with a `[build-system]` table and the `[project]` table for new projects, and setuptools is a fully supported backend for this.[^pypa-pyproject]

```text
sphinx-subdivided-toctree/
├── pyproject.toml
├── LICENSE                      # GPL-3.0-only text
├── NOTICE                       # provenance / attribution / modification notices
├── README.md
├── src/
│   └── sphinx_subdivided_toctree/
│       ├── __init__.py          # setup(), config registration, caption logic
│       └── static/
│           └── subdivided_toctree.css
└── tests/
    └── ...                      # fixtures + driver (test extra)
```

Recommended `pyproject.toml` (illustrative, not implemented):

```toml
[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "sphinx-subdivided-toctree"
version = "0.1.0"
description = "Native nested toctree captions and group dividers for Sphinx HTML sidebars."
readme = "README.md"
requires-python = ">=3.10"
license = "GPL-3.0-only"
license-files = ["LICENSE", "NOTICE"]
dependencies = [
  "sphinx>=7.1,<10",
  "beautifulsoup4>=4.12",
]

[project.optional-dependencies]
test = [
  "pytest",
  "myst-parser",
  "canonical-sphinx",
  "furo",
  "ulwazi",
  "sphinx-basic-ng",
]

[project.urls]
Repository = "https://github.com/msuchane/sphinx-subdivided-toctree"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
sphinx_subdivided_toctree = ["static/*.css"]
```

Rationale, tied to sources:

- **Distribution vs. import name.** The distribution name `sphinx-subdivided-toctree` and import name `sphinx_subdivided_toctree` differ only by normalization, which PyPA treats as equivalent (runs of `-`/`_`/`.` compare equal). This matches the ticket's fixed names.[^pypa-pyproject]
- **License expression.** `GPL-3.0-only` is a valid SPDX identifier, distinct from `GPL-3.0-or-later`. The modern `license = "GPL-3.0-only"` string form plus `license-files` requires setuptools `>=77.0.3`, hence the build-system floor.[^spdx][^pypa-pyproject]
- **CSS as package data.** setuptools' `package-data` (`[tool.setuptools.package-data]`) includes non-Python files from inside the package directory into both sdist and wheel without needing `MANIFEST.in` or a VCS plugin. This is the recommended mechanism for files the package reads at runtime.[^setuptools-data]
- **License/notice/docs in distributions.** `license-files` globbing pulls `LICENSE` and `NOTICE` into the archives; `readme` carries `README.md`. This satisfies the requirement that source and wheel distributions include license, notices, and documentation.[^pypa-pyproject]

## 3. CSS packaging and the Sphinx static-file mechanism (version-critical)

The extension must ship CSS and have it copied into the HTML output's `_static` directory and linked on pages. Sphinx offers two relevant APIs:

- `Sphinx.add_css_file(filename)` registers a stylesheet for inclusion; the file must be present in `_static` at build time, and extension developers are told to register a directory whose contents are copied there. It exists in the installed Sphinx 7.4.7.[^appapi][^env]
- `Sphinx.add_static_dir(path)` is the documented helper that copies a package directory into `_static` — **but it was added in Sphinx 9.1 and is absent from the validated Sphinx 7.4.7** (verified: `add_static_dir` is not an attribute of `Sphinx` in the local install).[^appapi][^env]

Therefore the package must **not** rely on `add_static_dir()`. The correct, version-compatible pattern is the one Sphinx's own bundled `graphviz` extension uses: append an absolute path to `config.html_static_path` inside a `config-inited` handler, and call `app.add_css_file(...)` in `setup()`. The HTML builder's `copy_html_static_files()` iterates `config.html_static_path` and copies each entry (file or directory) into `_static`; because it uses `os.path.join(confdir, entry)`, an absolute entry is used verbatim.[^graphviz][^htmlbuilder][^copyasset]

Concretely, the extension's `setup()` should (a) register the config value, (b) connect `config-inited` to a handler that appends `Path(__file__).parent / "static"` (absolute) to `config.html_static_path`, and (c) call `app.add_css_file("subdivided_toctree.css")` gated on the config value. This works on Sphinx 7.4.7 and forward, avoiding any hard dependency on 9.1.

## 4. Public configuration surface

The only public configuration is `subdivided_toctree_css`, a Boolean defaulting to `True`, controlling all bundled CSS (not caption insertion, warnings, or structural classes). Register it with `app.add_config_value("subdivided_toctree_css", True, "html", types=[bool])`. The `add_config_value` API (name, default, rebuild, types) is stable and present in 7.4.7; the `"html"` rebuild trigger is appropriate because toggling CSS changes HTML output.[^appapi] No other public config, no compatibility alias, and no arbitrary-theme claims are introduced.

## 5. Runtime vs. test dependencies

- **Runtime (`dependencies`):** `sphinx`, `beautifulsoup4` only — these are the sole imports in the implementation.[^local-impl]
- **Test (`optional-dependencies.test`):** `pytest`, `myst-parser`, `canonical-sphinx`, `furo`, `ulwazi`, `sphinx-basic-ng`. The fixtures build with `extensions = ["myst_parser", "ulwazi" | "canonical_sphinx"]` and set `html_theme` to `ulwazi` or `canonical_sphinx_theme`; Furo and sphinx-basic-ng are pulled in by the Canonical/Furo stack.[^fixture-conf][^env] Keeping them in an extra means a downstream consumer that only needs the runtime does not install any theme.

Avoid exact pins in metadata; use the ranges above. Pinning for reproducibility is the *consumer's* job (the target already pins the extension by full commit via `git+https`), not the package's metadata.[^ticket01]

## 6. Test/CI matrix recommendation

Only Python 3.14.4 is available locally, so the local run covers a single cell.[^env] Recommend a CI matrix that spans the practical range and both validated theme stacks:

- **Python:** 3.10 (floor, Canonical/Furo only), 3.11/3.12 (adds Ulwazi, which needs `>=3.11.5`), 3.13, 3.14 (latest, matches local).
- **Sphinx:** the lowest supported (`7.1.x`/`7.4.x`) and the newest installable within `<10`, to catch API drift — noting `add_static_dir` is intentionally unused so 9.x is safe.
- **Theme stacks:** Canonical/Furo (`canonical-sphinx` + `furo`) and Ulwazi (`ulwazi`), driven through the existing fixtures (`positive`, `ambiguous`, `mismatched`) for both `html` and `dirhtml` builders.[^local-tests]

Document only the cells that actually pass as "tested"; the wider metadata range is a compatibility allowance, not a support promise.

## 7. Name availability and metadata issues

- **PyPI name:** `https://pypi.org/pypi/sphinx-subdivided-toctree/json` and the normalized `sphinx_subdivided_toctree` variant both returned **HTTP 404 ("Not Found")** on 2026-12-02, i.e. the name is **available** as of this writing. Availability was verified over the network; it is not a reservation and could change before any upload. PyPI publication is out of scope for this effort regardless.[^pypi-name]
- **GitHub install source:** the public repository `msuchane/sphinx-subdivided-toctree` at the current public commit has no packaging metadata, so the pinned `git+https` requirement must target a later commit that contains this `pyproject.toml`.[^ticket01]
- **No metadata blockers found:** the chosen names normalize cleanly, `GPL-3.0-only` is a recognized SPDX id, and the dependency ranges are mutually satisfiable across the validated fixtures.[^spdx][^env]

## 8. What remains open (depends on ticket 04)

This ticket fixes the packaging and version-support contract. It does **not** fix the exact CSS content, the divider selectors/variables, or the browser-validation acceptance gates; those are owned by ticket 04 (`04-specify-divider-css-and-validation.md`). The `static/subdivided_toctree.css` file referenced here is a packaging placeholder whose final rules and validation criteria are deferred to that ticket. Implementation sequencing and acceptance gates that depend on the CSS decision are likewise left open.

## Sources

[^local-conf]: `docs/conf.py` in this repository: `sys.path.insert(0, ... / "_ext")` and `extensions = ["submenu_captions"]`.

[^fixture-conf]: `tests/fixtures/positive/conf.py`: path injection of `docs/_ext`, `extensions = ["myst_parser", "ulwazi" if use_ulwazi else "canonical_sphinx"]`, `html_theme = "ulwazi" | "canonical_sphinx_theme"`.

[^local-impl]: `docs/_ext/submenu_captions.py`: imports `from bs4 import BeautifulSoup`, `from sphinx import addnodes`, `from sphinx.application import Sphinx`, `from sphinx.util import logging`; uses `zip(..., strict=True)`; `setup()` connects `html-page-context` and returns `parallel_read_safe`/`parallel_write_safe`.

[^local-tests]: `tests/test_submenu_captions.py`: drives `sphinx-build` over fixtures with `SUBMENU_CAPTIONS_THEME` of `canonical`/`ulwazi` and builders; imports `pytest` and `bs4`.

[^ticket01]: Prior research, [`01-licensing-and-direct-vcs-installation.md`](01-licensing-and-direct-vcs-installation.md): public commit `0703eb06bcbeb2a2069dd845a0b1c21e575c01fe` has no `pyproject.toml`/`setup.py`/`setup.cfg`; target installs via full-commit-pinned `git+https` in `docs/requirements.txt` on Read the Docs.

[^env]: Read-only inspection of the project virtual environment (`.venv`) distribution metadata via `importlib.metadata`: versions, `Requires-Python`, and `Requires-Dist` for Sphinx 7.4.7, beautifulsoup4 4.15.0, canonical-sphinx 0.7.1, Furo 2025.12.19, Ulwazi 1.0.3, sphinx-basic-ng 1.0.0b2, myst-parser 4.0.1, pytest 9.2.0; `python --version` = 3.14.4; only `/usr/bin/python3.14` present. `add_static_dir` confirmed absent from `sphinx.application.Sphinx` in 7.4.7; `add_css_file` and `add_config_value` present.

[^pypa-pyproject]: Python Packaging Authority, [Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/): `[build-system]`/`[project]` tables, name normalization, `license` SPDX string + `license-files` (setuptools `>=77.0.3`), `dependencies`/`optional-dependencies`, `requires-python`, `readme`, `urls`.

[^spdx]: SPDX, [GNU General Public License v3.0 only — `GPL-3.0-only`](https://spdx.org/licenses/GPL-3.0-only.html): valid short identifier, distinguished from `GPL-3.0-or-later`.

[^setuptools-data]: setuptools, [Data Files Support](https://setuptools.pypa.io/en/latest/userguide/datafiles.html): `package-data`/`[tool.setuptools.package-data]` includes package-internal non-Python files into sdist and wheel; recommended over `MANIFEST.in` for runtime data files.

[^appapi]: Sphinx, [Application API](https://www.sphinx-doc.org/en/master/extdev/appapi.html): `add_config_value(name, default, rebuild, types)`; `add_css_file(filename, ...)` (added 1.0) and its note that extension developers register a static directory; `add_static_dir(path)` documented as **Added in version 9.1**.

[^graphviz]: Sphinx 7.4.7 bundled `sphinx/ext/graphviz.py` (installed): `on_config_inited` does `config.html_static_path.append(css_path)`; `setup()` calls `app.add_css_file('graphviz.css')` and `app.connect('config-inited', on_config_inited)`.

[^htmlbuilder]: Sphinx 7.4.7 `sphinx/builders/html/__init__.py` (installed): `copy_static_files()` → `copy_html_static_files()` iterates `self.config.html_static_path` calling `copy_asset(path.join(self.confdir, entry), .../_static)`.

[^copyasset]: Sphinx 7.4.7 `sphinx/util/fileutil.py` (installed): `copy_asset(source, destination, ...)` copies a source file or directory recursively; `os.path.join(confdir, entry)` yields `entry` unchanged when `entry` is absolute.

[^pypi-name]: PyPI JSON API, queried 2026-12-02: `https://pypi.org/pypi/sphinx-subdivided-toctree/json` and `https://pypi.org/pypi/sphinx_subdivided_toctree/json` both returned HTTP 404 `{"message": "Not Found"}`.
