# Portable Sphinx extension

Date: 2026-12-02
Status: Implementation-ready specification; no production implementation included
Target package: `sphinx-subdivided-toctree`
Target consumer: `unified-ubuntu-documentation`, branch `submenu-captions`

## Goal

Extract the proven nested-sidebar-caption customization into an installable, documented, GPL-3.0-only Sphinx extension. Preserve strict navigation alignment and existing document output, ship the selected group-ending divider treatment for Canonical/Furo and Ulwazi, and migrate the real documentation project to a commit-pinned GitHub dependency without waiting for PyPI.

## Fixed public contract

- Distribution: `sphinx-subdivided-toctree`.
- Import and Sphinx extension name: `sphinx_subdivided_toctree`.
- Activation: `extensions = ["sphinx_subdivided_toctree"]`.
- Configuration: `subdivided_toctree_css`, a Boolean defaulting to `True`, registered with HTML rebuild semantics.
- No `submenu_captions` compatibility alias and no supported public Python helpers.
- Supported behavior is limited to the validated Canonical/Furo and Ulwazi HTML/dirhtml navigation contracts. Do not claim arbitrary theme or toctree-transforming-extension support.

With CSS enabled, the extension copies and links its bundled stylesheet on HTML builds. With `subdivided_toctree_css = False`, it neither copies nor links that stylesheet; caption insertion, warnings, and structural classes remain active.

## Package and project layout

Use a setuptools-backed, `pyproject.toml`-only `src` layout:

```text
pyproject.toml
LICENSE
NOTICE
README.md
src/sphinx_subdivided_toctree/
    __init__.py
    static/subdivided_toctree.css
tests/
    fixtures/
    test_subdivided_toctree.py
    browser checks
docs/
    extension documentation or a minimal documentation configuration
.github/workflows/
    test workflow
```

Use `setuptools>=77.0.3`, version `0.1.0`, `license = "GPL-3.0-only"`, and include `LICENSE`, `NOTICE`, and `README.md` in distributions. Declare:

```toml
requires-python = ">=3.10"
dependencies = [
    "sphinx>=7.1,<10",
    "beautifulsoup4>=4.12",
]
```

Keep pytest, MyST, themes, and browser tooling in test/development extras rather than runtime dependencies. Ship `static/*.css` as setuptools package data. The PyPI name was available when checked on 2026-12-02, but publication is out of scope.

`LICENSE` contains GPLv3. `NOTICE` records that the implementation originated as part of this extension effort, was temporarily exercised in `unified-ubuntu-documentation` as a testing site, and was consolidated/relicensed under GPL-3.0-only with the relevant source references and dated modification notices. Preserve applicable attribution and BY-SA provenance rather than implying that the GPL selection erases history.

## Core implementation reconciliation

Move the strict implementation in `docs/_ext/submenu_captions.py` into `src/sphinx_subdivided_toctree/__init__.py`; do not start from the target's simplified module. Preserve:

1. The priority-400 `html-page-context` wrapper around the pre-theme `toctree()` callable.
2. Delegation unless `titles_only is True`, including the correct positional index `args[2]`, and exactly one original call for navigation-shaped calls.
3. Source groups from raw `env.tocs` nodes, including uncaptioned groups for positional alignment and hidden-group handling.
4. Direct-link submenu lookup, internal-link matching, external URLs, custom titles, duplicate leaf entries, and builder-generated relative URLs.
5. Fail-closed behavior and actionable warnings for ambiguous inclusion, missing direct lists, unequal entry counts, and positional mismatches.
6. Native caption-only markup, source ordering, no caption deduplication, no list splitting, and unchanged root captions, article bodies, breadcrumbs, current-page state, and non-HTML output.

Add the target's later divider behavior to the strict implementation: after alignment succeeds and before inserting captions, add `submenu-caption-group-end` to the last existing direct `<li>` of every nonempty captioned group. Preserve all existing classes. Do not mark empty or uncaptioned groups. Failure paths add neither captions nor markers and return the original fragment unchanged.

Rename warning type/subtype namespaces from the local `submenu_captions` vocabulary to `subdivided_toctree` while retaining actionable messages and expected-warning tests.

Remove `docs/_ext/submenu_captions.py` and the path-injection setup after fixtures use the installed package. Do not leave two import paths that can select different implementations.

## Stylesheet loading

Use the Sphinx-7-compatible pattern demonstrated by Sphinx's bundled Graphviz extension:

- Register `subdivided_toctree_css` in `setup()`.
- During `config-inited`, if the value is `True`, append the package's absolute `static/` directory to `config.html_static_path` and call `app.add_css_file("subdivided_toctree.css")`.
- If the value is `False`, do neither.
- Do not use `Sphinx.add_static_dir()`, which is unavailable in the validated Sphinx 7.4.7.

Add tests proving both the copied asset and stylesheet link follow the setting, while structural behavior remains identical when it is disabled.

## Bundled CSS

Package the exact selected Canonical/Furo rules:

```css
.sidebar-tree .toctree-caption .caption {
    color: color-mix(
        in srgb,
        var(--color-sidebar-caption-text) 85%,
        var(--color-sidebar-background)
    );
    margin: 0;
}

.sidebar-tree li.toctree-caption:not(:first-child) {
    margin-top: var(--sidebar-item-spacing-vertical);
}

.sidebar-tree li.submenu-caption-group-end::after {
    background-color: var(--color-background-border);
    bottom: 0;
    content: "";
    height: 1px;
    left: var(--sidebar-item-spacing-horizontal);
    pointer-events: none;
    position: absolute;
    right: var(--sidebar-item-spacing-horizontal);
    z-index: 1;
}
```

Package this basic Ulwazi adaptation:

```css
.p-side-navigation--raw-html .toctree-caption .caption {
    color: var(--vf-color-text-default);
    margin: 0;
}

.p-side-navigation--raw-html li.toctree-caption:not(:first-child) {
    margin-top: 0.5rem;
}

.p-side-navigation--raw-html li.submenu-caption-group-end::after {
    background-color: var(--vf-color-border-low-contrast);
    bottom: 0;
    content: "";
    height: 1px;
    left: 1.1875rem;
    pointer-events: none;
    position: absolute;
    right: 0;
    z-index: 1;
}
```

The Ulwazi values are a starting point requiring browser validation, not a claim of completed visual support. Do not add the redundant prototype `body.is-dark` override. Do not add the deferred hover/focus inset, JavaScript, list wrappers, or split lists.

## Test and CI contract

### Fixture behavior

Convert all fixtures to load `sphinx_subdivided_toctree` from the installed package. Retain the positive, mismatched, missing-list, rewritten-entry, and ambiguous-inclusion cases for Canonical/Furo and Ulwazi under both HTML and dirhtml.

In addition to the existing assertions, verify:

- Every nonempty captioned group has exactly one group-end marker on its last original item.
- Empty and uncaptioned groups have no marker.
- Existing item classes and all original navigation state survive.
- Removing generated caption items and marker classes reproduces the disabled-extension navigation baseline.
- Failure cases emit the renamed warnings and remain byte-for-byte unchanged.
- CSS enabled/disabled behavior follows the public setting without changing navigation semantics.
- Ulwazi breadcrumbs and help links remain unchanged.

Run positive builds with warnings treated as errors and negative builds as explicit expected-warning tests. Add a small non-HTML fixture/build assertion proving that enabling the extension does not alter LaTeX document output or require the bundled CSS.

### Browser behavior

Extend the existing Chromium checks and run them against dirhtml for both themes at desktop and narrow/mobile sizes. Cover:

- Adjacent caption groups and visible `1px` dividers.
- Nested-group alignment, including the fixed Ulwazi left inset.
- Long captions, wrapping, overflow, and divider overlap.
- Light/dark divider colors.
- Current-page indicators, hover backgrounds, and focus outlines.
- Collapsed/manual/descendant expansion, ancestor captions, controls, and mobile drawer behavior.
- CSS-disabled output retaining native theme presentation without bundled divider rules.

The earlier Ulwazi prototype performed DOM inspection only. Do not report its browser checks as passing until these commands actually run. If browser tooling is unavailable, report the skipped checks and manual follow-up explicitly.

### Version matrix

The local environment validates only Python 3.14.4, Sphinx 7.4.7, Beautiful Soup 4.15.0, Canonical Sphinx 0.7.1, Furo 2025.12.19, Ulwazi 1.0.3, sphinx-basic-ng 1.0.0b2, and MyST 4.0.1.

CI should exercise:

- Python 3.10 for the Canonical/Furo floor where dependencies permit.
- Python 3.11.5+ through current supported Python for both themes; Ulwazi itself requires Python 3.11.5+.
- Lowest and newest installable Sphinx versions within the declared range, with dependency-aware cells.
- Both themes and both HTML builders.

MyST 4.0.1 requires Sphinx `<9`; do not claim that fixture stack validates Sphinx 9 merely because package metadata permits it. Add a compatible newer MyST cell or a direct extension-only test before claiming Sphinx 9 support. Documentation lists only cells that actually pass.

### Packaging checks

Build both sdist and wheel, inspect their contents, and verify they include Python code, CSS, license, notice, and readme metadata. Install the wheel into an isolated environment and run a fixture against that installation. Test a `git+https` installation only after the selected commit is public. Run byte-compilation, formatting/linting if configured, and `git diff --check`.

## Documentation

`README.md` and the package documentation must include:

- Installation from GitHub, including a full-commit requirement example.
- Activation and the default `subdivided_toctree_css = True` setting.
- A native non-root MyST `:caption:` example.
- Supported caption/group behavior and fail-closed warnings.
- Theme/builder compatibility actually exercised by CI.
- CSS opt-out and the structural classes available to custom themes.
- GPL-3.0-only licensing and provenance notice.
- The limitation that conditional/transformed navigation is unsupported unless strict alignment succeeds.

## Target migration

After local package validation:

1. Replace `submenu_captions` with `sphinx_subdivided_toctree` in `docs/conf.py` and remove the now-unneeded `_ext` path injection and local module.
2. Remove only the caption-specific rules from `docs/_static/css/custom.css`; retain unrelated target styling.
3. Move reusable target-side fixture coverage into the extension and remove duplicated generic tests/fixtures from the target. Keep target-specific integration validation.
4. Do not change document captions, headings, entries, or other content as part of extraction.
5. Build the target with the local package first. Run normal dirhtml and explicit HTML with warnings treated as errors, full LaTeX/PDF, and desktop/mobile browser checks. Compare navigation and article output against the pre-migration baseline, allowing only the intended consolidation of implementation/CSS delivery.
6. Commit and push the extension only when the user explicitly requests it. Obtain the full commit hash from public `main` after the push.
7. Add the target requirement:

   ```text
   sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@<FULL_40_HEX_COMMIT_SHA>
   ```

8. Validate installation from that public GitHub commit in a clean environment and rerun the target acceptance gates. Commit/push the target migration only with an explicit user request.

No dependency hash may refer to an unpushed or unpackageable commit.

## Implementation sequence

1. Add package metadata, license/notice/readme, and the `src` package; move the strict implementation and reconcile group-end markers.
2. Add packaged CSS and the Boolean static-asset loading behavior.
3. Convert and extend fixtures, unit/integration tests, browser checks, and non-HTML coverage.
4. Add CI and package-distribution validation; record only actual results.
5. Validate the target against the local package and remove duplicated target implementation/tests/CSS.
6. On explicit request, commit and push the extension, pin its public commit in the target, validate clean GitHub installation, and finalize the target migration.

## Evidence

- [Original implementation-ready behavior](../nested-sidebar-toctree-captions/spec.md)
- [Selected divider treatment](../nested-sidebar-caption-styling/issues/04-prototype-group-ending-dividers.md)
- [License and GitHub installation research](research/01-licensing-and-direct-vcs-installation.md)
- [Ulwazi divider investigation](research/ulwazi-investigation/REPORT.md)
- [Packaging and version-support research](research/03-packaging-and-version-support.md)
- [Divider CSS and validation research](research/04-divider-css-and-validation.md)
