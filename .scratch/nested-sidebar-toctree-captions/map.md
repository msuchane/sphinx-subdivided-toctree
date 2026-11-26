# Nested sidebar toctree captions

Labels: wayfinder:map

## Destination

Produce a validated, implementation-ready specification for the least invasive way to show toctree captions in the left global navigation sidebar when a deeply nested index page or its navigation branch is active in `unified-ubuntu-documentation`. Include a small representative target-project migration; do not implement the selected solution as part of this planning effort.

## Notes

- The target project authors in MyST Markdown, uses `canonical_sphinx` with a Furo-derived theme, and publishes dirhtml and PDF with warnings treated as errors.
- Captions may be genuine toctree captions or equivalent Markdown headings in the source, but the sidebar result must reuse the existing home-page caption presentation.
- Nested captions must be contextual to the active page or branch, not added indiscriminately to every sidebar.
- The sidebar behavior is HTML-specific. PDF must retain valid page-body toctree output without warnings or regressions; no PDF sidebar equivalent is required.
- Prefer native Sphinx behavior or existing infrastructure. Evaluate the already-installed `sphinx-structured-toc` before designing a new extension. A standalone extension remains acceptable if justified; an upstream PR is not the preferred route.
- Research tickets use the `research` skill. Human decision tickets use the `grilling` and `domain-modeling` skills.

## Decisions so far

- [Why do nested toctree captions disappear from the left sidebar?](issues/01-native-sidebar-caption-behavior.md): Sphinx drops nested captions during recursive global-toctree expansion; native configuration cannot restore them, but an HTML-only navigation-template override plus page-context helper is a promising minimal approach.
- [Can existing toctree extensions provide nested sidebar captions?](issues/02-existing-toctree-extensions.md): Neither `sphinx-structured-toc` nor `sphinx-filtered-toctree`, alone or composed, supplies contextual nested sidebar captions; structured TOC produces independent page-body lists instead.

## Not yet specified

- Authoring syntax: consecutive captioned toctrees, grouped labels within one toctree, ordinary MyST headings, or another syntax supported by the selected approach.
- The representative nested pages to migrate and the exact before/after authoring experience.
- Package architecture, compatibility policy, and test matrix if a standalone extension is selected.
- Validation details for contextual sidebar visibility, caption styling, dirhtml, and PDF once the approach is known.

## Out of scope

- Adding captions to the right-hand “On this page” sidebar.
- Showing every nested page’s captions throughout the global sidebar regardless of the active branch.
- A documentation-wide migration of `unified-ubuntu-documentation`.
- Implementing the selected solution during this planning effort.
