# 01: Show one nested sidebar caption in Canonical/Furo

**What to build:** A minimal end-to-end integration that makes one native, non-root toctree caption appear as a static label inside its owning left-navigation submenu. A compact fixture proves the behavior on current and unrelated pages without changing existing navigation links, root captions, page-body output, or non-HTML builders.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A compact MyST fixture on the specified Sphinx, Canonical, and Furo stack includes a nested index with one nonempty captioned toctree, a direct leaf, an unchanged root-caption control, and an unrelated page.
- [ ] The target-local HTML integration wraps the pre-theme navigation callable at the specified priority, delegates non-navigation-shaped calls unchanged, and calls the original callable exactly once for each navigation-shaped call.
- [ ] The nested sidebar caption occurs exactly once in its owning existing submenu on every rendered page, independent of the current page, using native caption markup without an anchor, nested list, expander, or current-page semantics.
- [ ] Existing navigation links, their order and URLs, current-page state, expander controls, root captions, article headings, body toctrees, and native body captions remain unchanged.
- [ ] HTML and dirhtml fixture builds pass with warnings treated as errors, including correct relative URLs from nested pages.
- [ ] The integration uses no theme template override and does not modify rendered page bodies, theme-specific navigation variables, or LaTeX state.
