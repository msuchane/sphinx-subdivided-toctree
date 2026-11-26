# 05: Verify the shared behavior with Ulwazi

**What to build:** Lightweight proof that the same target-local integration supplies static nested sidebar captions under Ulwazi without migrating the target project or adding a theme-specific template adapter. Ulwazi's navigation transformations, breadcrumbs, and optional help-link panel retain their existing behavior.

**Blocked by:** 03 — Fail closed on mismatched or ambiguous navigation branches

**Status:** ready-for-agent

- [ ] A small independent Sphinx fixture uses the specified Sphinx, Ulwazi, and sphinx-basic-ng versions and enables only MyST, the shared integration, and the selected theme; the target project is not migrated to Ulwazi.
- [ ] The shared positive fixture behavior passes under Ulwazi for HTML and dirhtml with warnings treated as errors, including static captions on every page, source ordering, mixed groups, nested and sibling branches, supported entry forms, unchanged links and current-page state, and unchanged body output.
- [ ] The separate mismatch and multiple-inclusion fixtures retain their fail-closed behavior and expected actionable warnings under Ulwazi.
- [ ] Breadcrumb generation remains unchanged, including the separate non-titles-only navigation call, and any enabled help-link panel remains outside the transformed toctree navigation.
- [ ] Caption-only items receive no expander or current-page link semantics, existing root captions remain unchanged, and no Ulwazi template override or preemptive CSS is introduced.
- [ ] When browser tooling is available, desktop and narrow-layout checks cover submenu visibility, manual and descendant expansion, controls, drawer behavior, wrapping, overflow, indentation, spacing, and separators; any necessary correction is narrowly scoped to inserted caption items.
- [ ] If the lightweight Ulwazi setup cannot be made to work without a lengthy migration or environment reconstruction, the check is skipped with an explicit implementation-report warning and manual build/browser follow-up instructions; Ulwazi validation is never claimed as passing when unrun.
