# 04: Migrate the representative installation navigation and validate target outputs

**What to build:** The representative target documentation change: the existing installation navigation branch is grouped under five native static sidebar captions without changing its entries or page-body structure. The target's HTML, dirhtml, PDF, and browser behavior is validated end to end, with any unavailable tooling reported honestly.

**Blocked by:** 03 — Fail closed on mismatched or ambiguous navigation branches

**Status:** ready-for-agent

- [ ] Only the representative installation index is migrated, adding the five specified native captions—Installation basics, Disk encryption, Dual boot, Autoinstallation, and Advanced installation and options—while preserving all headings, entries, and titles-only options.
- [ ] The installation submenu groups its existing entries under those captions on the installation index, direct and descendant leaves, nested child indices, and an unrelated current page; ordinary descendant headings never become sidebar captions.
- [ ] Manually expanding the installation folder on an unrelated page reveals all five static captions, opening descendant folders retains ancestor captions, and existing links, URLs, current-page state, and expander controls remain correct.
- [ ] Native captions may remain visible in the installation page body alongside existing headings; no body-caption suppression or broader documentation migration is introduced.
- [ ] The normal target dirhtml build and an explicit HTML-builder invocation both pass with warnings treated as errors.
- [ ] Full LaTeX/PDF generation passes with failure on warnings, and existing headings, body captions, document inclusion, contents metadata, and final PDF output remain valid.
- [ ] Desktop and narrow/mobile browser checks using dirhtml output cover collapsed visibility, manual and current-descendant expansion, controls, mobile drawer behavior, wrapping, overflow, indentation, spacing, separators, and the unchanged root-caption control.
- [ ] No CSS is added unless a concrete visual defect is found; any correction is narrowly scoped to inserted caption items in the affected navigation container and does not force top-level separator borders into nested lists.
- [ ] Every skipped browser, PDF, or other tooling check produces an explicit implementation-report warning and manual follow-up checklist; no unrun check is reported as passing.
