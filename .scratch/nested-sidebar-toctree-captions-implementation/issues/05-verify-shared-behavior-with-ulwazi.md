# 05: Verify the shared behavior with Ulwazi

**What to build:** Lightweight proof that the same target-local integration supplies static nested sidebar captions under Ulwazi without migrating the target project or adding a theme-specific template adapter. Ulwazi's navigation transformations, breadcrumbs, and optional help-link panel retain their existing behavior.

**Blocked by:** 03 — Fail closed on mismatched or ambiguous navigation branches

**Status:** ready-for-agent

- [x] A small independent Sphinx fixture uses the specified Sphinx, Ulwazi, and sphinx-basic-ng versions and enables only MyST, the shared integration, and the selected theme; the target project is not migrated to Ulwazi.
- [x] The shared positive fixture behavior passes under Ulwazi for HTML and dirhtml with warnings treated as errors, including static captions on every page, source ordering, mixed groups, nested and sibling branches, supported entry forms, unchanged links and current-page state, and unchanged body output.
- [x] The separate mismatch and multiple-inclusion fixtures retain their fail-closed behavior and expected actionable warnings under Ulwazi.
- [x] Breadcrumb generation remains unchanged, including the separate non-titles-only navigation call, and any enabled help-link panel remains outside the transformed toctree navigation.
- [x] Caption-only items receive no expander or current-page link semantics, existing root captions remain unchanged, and no Ulwazi template override or preemptive CSS is introduced.
- [x] When browser tooling is available, desktop and narrow-layout checks cover submenu visibility, manual and descendant expansion, controls, drawer behavior, wrapping, overflow, indentation, spacing, and separators; any necessary correction is narrowly scoped to inserted caption items.
- [x] If the lightweight Ulwazi setup cannot be made to work without a lengthy migration or environment reconstruction, the check is skipped with an explicit implementation-report warning and manual build/browser follow-up instructions; Ulwazi validation is never claimed as passing when unrun.

## Comments

### Implementation report

- Added a theme-selectable independent fixture stack using Sphinx 7.4.7, Ulwazi 1.0.3, and sphinx-basic-ng 1.0.0b2. Ulwazi builds load only MyST, Ulwazi, the shared `submenu_captions` integration, and the mismatch fixture's intentional navigation filter where applicable. The representative target project was not migrated or modified.
- Expanded the shared positive fixture with a separately captioned sibling branch, a hidden entry, an empty captioned group, and an ordinary duplicate leaf. HTML and dirhtml builds pass with warnings treated as errors. Artifact assertions cover every page, source ordering, mixed groups, nested and sibling captions, custom and external entries, duplicate entries, current-page state, expanders, root captions, and unchanged article output. Removing only generated caption items makes the enabled navigation exactly match the disabled-extension baseline.
- All four mismatch/ambiguity cases pass under Ulwazi for both builders with their expected actionable warnings and byte-for-byte unchanged navigation. The search breadcrumb map is unchanged and nonempty, including the separate `titles_only=False` path. Configured help links retain their native markup outside the toctree lists.
- `tests/check_ulwazi_browser.py` passed against dirhtml output in headless Chromium at 1280×900 and 390×844. It covered collapsed visibility, manual and current-descendant expansion, nested and sibling branches, controls, drawer open/close, wrapping, overflow, indentation, spacing, and separators. Desktop and narrow screenshots were inspected; no visual defect, CSS change, or template override was needed.
- Full suite: 21 tests passed. Python byte-compilation and `git diff --check` passed. No Ulwazi build or browser check was skipped.
