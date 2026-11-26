# Nested sidebar toctree captions

Labels: wayfinder:map

## Destination

Produce a validated, implementation-ready specification for the least invasive way to show native toctree captions as static labels inside their left global navigation submenus in `unified-ubuntu-documentation`. Include a small representative target-project migration; do not implement the selected solution as part of this planning effort.

## Notes

- The target project authors in MyST Markdown, uses `canonical_sphinx` with a Furo-derived theme on branch `submenu-captions`, and publishes dirhtml and PDF with warnings treated as errors. Future compatibility with Ulwazi should be checked through a lightweight fixture.
- Only genuine native toctree captions supply sidebar labels; ordinary Markdown headings have no influence. Reuse each theme's native caption presentation.
- Captions are static elements of every eligible navigation submenu, independent of the current page. Submenu expansion alone controls their visibility.
- The sidebar behavior is HTML-specific. PDF must retain valid page-body toctree output without warnings or regressions; no PDF sidebar equivalent is required.
- Prefer native Sphinx behavior or existing infrastructure. Evaluate the already-installed `sphinx-structured-toc` before designing a new extension. A standalone extension remains acceptable if justified; an upstream PR is not the preferred route.
- Research tickets use the `research` skill. Human decision tickets use the `grilling` and `domain-modeling` skills.

## Decisions so far

- [Why do nested toctree captions disappear from the left sidebar?](issues/01-native-sidebar-caption-behavior.md): Sphinx drops nested captions during recursive global-toctree expansion; native configuration cannot restore them, but an HTML-only navigation-template override plus page-context helper is a promising minimal approach.
- [Can existing toctree extensions provide nested sidebar captions?](issues/02-existing-toctree-extensions.md): Neither `sphinx-structured-toc` nor `sphinx-filtered-toctree`, alone or composed, supplies contextual nested sidebar captions; structured TOC produces independent page-body lists instead.
- [Which approach should the specification select?](issues/03-select-least-invasive-approach.md): Use a target-local, pre-theme `toctree()` wrapper to insert static native captions into every eligible submenu; the [implementation-ready specification](spec.md) defines the algorithm, migration, and validation.

## Not yet specified

None. The route to the destination is fully specified in [the implementation-ready specification](spec.md).

## Out of scope

- Adding captions to the right-hand “On this page” sidebar.
- Suppressing native page-body captions in the initial implementation.
- Displaying every nested caption expanded at once regardless of submenu collapse state.
- A documentation-wide migration of `unified-ubuntu-documentation`.
- Migrating the target project to Ulwazi; only a lightweight compatibility fixture is in scope.
- Creating a standalone package or pursuing an upstream change in this effort.
- Implementing the selected solution during this planning effort.
