# 03: Bundled CSS and `subdivided_toctree_css` config

**What to build:** The exact Canonical/Furo and Ulwazi CSS rules ship as `static/subdivided_toctree.css` package data. The `subdivided_toctree_css` Boolean config (default `True`, HTML rebuild) is registered in `setup()`. During `config-inited`, when `True`, the static dir is appended to `html_static_path` and `add_css_file("subdivided_toctree.css")` is called; when `False`, neither happens. Structural behavior (captions, markers, warnings) is identical regardless of the CSS setting.

**Blocked by:** 02 (Core extension)

**Status:** ready-for-agent

- [ ] `subdivided_toctree_css` is registered in `setup()` as a Boolean defaulting to `True` with HTML rebuild semantics
- [ ] During `config-inited`, if `True`: the package's absolute `static/` directory is appended to `config.html_static_path` and `app.add_css_file("subdivided_toctree.css")` is called
- [ ] If `False`: neither static dir append nor CSS file link occurs
- [ ] `Sphinx.add_static_dir()` is NOT used (unavailable in Sphinx 7.4.7)
- [ ] `static/subdivided_toctree.css` contains the exact Canonical/Furo rules (caption color/margin, caption spacing, group-end divider with `submenu-caption-group-end::after`)
- [ ] `static/subdivided_toctree.css` contains the basic Ulwazi adaptation (`.p-side-navigation--raw-html` selectors, `left: 1.1875rem`, `right: 0`, `var(--vf-color-border-low-contrast)`)
- [ ] No redundant `body.is-dark` override
- [ ] No deferred hover/focus inset, JavaScript, list wrappers, or split lists
- [ ] CSS is shipped as setuptools package data
- [ ] Caption insertion, warnings, and structural classes remain active when CSS is disabled
