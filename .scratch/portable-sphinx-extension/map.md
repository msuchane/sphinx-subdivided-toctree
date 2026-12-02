# Portable Sphinx extension

Labels: wayfinder:map

## Destination

Deliver a tested, documented, installable `sphinx-subdivided-toctree` package that supplies native nested sidebar captions and the selected divider presentation on the validated Canonical/Furo and Ulwazi stacks. Finish by migrating `unified-ubuntu-documentation` to a full-commit-pinned GitHub dependency and removing its duplicated implementation, generic tests, and caption CSS; publishing to PyPI is not required.

## Notes

- This planning effort produces decisions and an implementation-ready specification, not the package or migration itself.
- Combine the strict fail-closed implementation and broad tests already in this repository with the target project's later group-ending divider marker and CSS. Neither existing module is the complete baseline by itself.
- The distribution and import name are `sphinx-subdivided-toctree` and `sphinx_subdivided_toctree`; there is no legacy `submenu_captions` compatibility alias. The public API is Sphinx activation and configuration only.
- `subdivided_toctree_css` is a Boolean `conf.py` value defaulting to `True`. It controls all bundled CSS, not caption insertion, warnings, or structural classes.
- Include the selected static group-ending divider for Canonical/Furo and a basic Ulwazi adaptation. The hover/focus inset is excluded.
- The package is licensed `GPL-3.0-only`. The user considers the implementation integral to and originating in this extension effort; the documentation repository served only as a testing site. Preserve provenance, attribution, source, and dated modification notices.
- Until releases exist, the target installs directly from `https://github.com/msuchane/sphinx-subdivided-toctree.git` using pip's `git+https` support and a full commit from public `main`. Committing and pushing require an explicit user request.
- Support only validated HTML/dirhtml theme stacks; do not claim arbitrary theme compatibility. Non-HTML output remains unchanged. Metadata may allow a practical Python/Sphinx range, but documentation claims only tested versions.
- Research tickets use the `research` skill. Human decision tickets use `grilling` and `domain-modeling`.

## Decisions so far

- [Which license and installation route should the extracted extension use?](issues/01-select-license-and-installation-route.md): Use `GPL-3.0-only`; install the package in the target through a full-commit-pinned HTTPS GitHub requirement without waiting for PyPI.
- [How should adjacent caption groups be separated in Ulwazi?](issues/02-select-ulwazi-divider-treatment.md): Ulwazi has no native inter-group divider; adapt the selected `1px` group-ending divider with Vanilla variables and validate it in browsers.
- [Which packaging and version-support contract should the extension adopt?](issues/03-define-packaging-and-version-support.md): `src`-layout setuptools package (`pyproject.toml` only); runtime deps `sphinx>=7.1,<10` + `beautifulsoup4>=4.12`, `requires-python>=3.10`; themes/MyST/pytest in a `test` extra; CSS shipped as package data and injected via `config-inited` + `add_css_file` (not `add_static_dir`, absent in Sphinx 7.4.7); single public config `subdivided_toctree_css=True`; PyPI name verified available 2026-12-02. See [packaging research](research/03-packaging-and-version-support.md).
- [What exact CSS and validation should the bundled divider treatment require?](issues/04-specify-divider-css-and-validation.md): Package the Canonical/Furo production CSS as-is and the basic Ulwazi adaptation with `left: 1.1875rem`, `right: 0`, and `var(--vf-color-border-low-contrast)`; both use the `submenu-caption-group-end` marker and a `1px` pseudo-element divider. `subdivided_toctree_css = False` suppresses all bundled CSS. Ulwazi browser checks remain outstanding.
- [What implementation sequence and acceptance gates complete the extraction?](issues/05-define-implementation-and-migration-contract.md): The [implementation-ready specification](spec.md) defines packaging, strict-core/divider reconciliation, tests and browser gates, documentation, target cleanup, and the explicitly authorized publish-and-pin workflow.

## Not yet specified

None. The route to the destination is fully specified in [the implementation-ready specification](spec.md). Outstanding browser runs and target builds are validation work, not unresolved decisions.

## Out of scope

- Publishing to PyPI or establishing a release process in this effort.
- Supporting arbitrary Sphinx themes or every toctree-transforming extension.
- The deferred hover/focus whole-group inset and its event handling.
- Suppressing native page-body captions or changing PDF/LaTeX output.
- A compatibility alias for the target-local `submenu_captions` module.
- Committing, pushing, or changing the target dependency hash without an explicit user request.
