# 04: Test fixtures and unit/integration tests

**What to build:** All existing fixtures (positive, mismatched, missing-list, rewritten-entry, ambiguous-inclusion) load `sphinx_subdivided_toctree` from the installed package instead of the local `_ext` path. New assertions verify group-end markers, CSS behavior, and non-HTML output. Positive builds run with `-W`; negative builds assert expected warnings.

**Blocked by:** 03 (Bundled CSS and config)

**Status:** ready-for-agent

- [ ] All fixtures load `sphinx_subdivided_toctree` from the installed package (no `_ext` path injection)
- [ ] Positive, mismatched, missing-list, rewritten-entry, and ambiguous-inclusion cases retained for Canonical/Furo and Ulwazi under both HTML and dirhtml
- [ ] Every nonempty captioned group has exactly one `submenu-caption-group-end` marker on its last original item
- [ ] Empty and uncaptioned groups have no marker
- [ ] Existing item classes and all original navigation state survive
- [ ] Removing generated caption items and marker classes reproduces the disabled-extension navigation baseline
- [ ] Failure cases emit renamed `subdivided_toctree` warnings and remain byte-for-byte unchanged
- [ ] CSS enabled: bundled stylesheet is copied and linked in HTML output
- [ ] CSS disabled: stylesheet is neither copied nor linked; structural behavior identical
- [ ] Ulwazi breadcrumbs and help links remain unchanged
- [ ] Positive builds pass with warnings treated as errors (`-W`)
- [ ] Negative builds are explicit expected-warning tests
- [ ] Non-HTML fixture/build assertion proves enabling the extension does not alter LaTeX document output or require the bundled CSS
