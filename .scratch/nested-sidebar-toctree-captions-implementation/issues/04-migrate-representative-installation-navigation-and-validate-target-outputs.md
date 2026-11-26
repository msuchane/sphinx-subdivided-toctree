# 04: Migrate the representative installation navigation and validate target outputs

**What to build:** The representative target documentation change: the existing installation navigation branch is grouped under five native static sidebar captions without changing its entries or page-body structure. The target's HTML, dirhtml, PDF, and browser behavior is validated end to end, with any unavailable tooling reported honestly.

**Blocked by:** 03 — Fail closed on mismatched or ambiguous navigation branches

**Status:** ready-for-agent

- [x] Only the representative installation index is migrated, adding the five specified native captions—Installation basics, Disk encryption, Dual boot, Autoinstallation, and Advanced installation and options—while preserving all headings, entries, and titles-only options.
- [x] The installation submenu groups its existing entries under those captions on the installation index, direct and descendant leaves, nested child indices, and an unrelated current page; ordinary descendant headings never become sidebar captions.
- [x] Manually expanding the installation folder on an unrelated page reveals all five static captions, opening descendant folders retains ancestor captions, and existing links, URLs, current-page state, and expander controls remain correct.
- [x] Native captions may remain visible in the installation page body alongside existing headings; no body-caption suppression or broader documentation migration is introduced.
- [x] The normal target dirhtml build and an explicit HTML-builder invocation both pass with warnings treated as errors.
- [x] Full LaTeX/PDF generation passes with failure on warnings, and existing headings, body captions, document inclusion, contents metadata, and final PDF output remain valid.
- [x] Desktop and narrow/mobile browser checks using dirhtml output cover collapsed visibility, manual and current-descendant expansion, controls, mobile drawer behavior, wrapping, overflow, indentation, spacing, separators, and the unchanged root-caption control.
- [x] No CSS is added unless a concrete visual defect is found; any correction is narrowly scoped to inserted caption items in the affected navigation container and does not force top-level separator borders into nested lists.
- [x] Every skipped browser, PDF, or other tooling check produces an explicit implementation-report warning and manual follow-up checklist; no unrun check is reported as passing.

## Comments

### Implementation report

Implemented on target branch `submenu-captions` in `unified-ubuntu-documentation`:

- Migration commit `a64ab75` adds only the five specified `:caption:` options to `docs/installation/index.md`; headings, entries, and `:titlesonly:` options are unchanged. Separate prerequisite commit `73230e2` adds the extension's missing parallel-safety metadata so the required warning-free builds can pass. No CSS or body-caption suppression was added.
- A clean normal `make html` dirhtml build passed with `--fail-on-warning`. A separate explicit `sphinx-build --fail-on-warning --keep-going -b html` invocation also passed. The clean build was necessary because an incremental Sphinx build did not rewrite every page whose global navigation changed.
- Artifact checks passed for both builders on nine pages: the installation index, direct leaf, disk-encryption index and leaf, dual-boot index and leaf, advanced-installation index and leaf, and unrelated accessibility index. They verified all five captions exactly once and in source order, existing links and resolved URLs, current-page classes, expander controls, hidden/advanced entries with custom titles, native body captions and headings, and no captions generated from ordinary descendant headings.
- Headless Chromium checks passed at 1280×900 and 390×844 against dirhtml output. They covered collapsed visibility, manual unrelated-branch expansion, current-descendant expansion, nested folders retaining ancestor captions, controls, mobile drawer open/close, wrapping, overflow, indentation, spacing, and nested separator borders. Screenshot inspection found no visual defect. The target root has no active native caption (the only root-caption example is commented out), so additional desktop and mobile Chromium checks used the shared positive fixture and confirmed that its native root caption remains visible and outside the generated caption items.
- Full target suite: 4 tests passed. Shared positive/negative fixture suite: 10 tests passed. Extension byte-compilation and `git diff --check` passed.

**PDF validation completed.** After installing the LaTeX and Mermaid prerequisites, the full target LaTeX build passed with `--fail-on-warning --keep-going`, and all five Mermaid diagrams rendered. The user manually completed the PDF build and verified that the final `ubuntuos.pdf` opens and renders correctly, including contents metadata, installation headings and document inclusion, and acceptable native body-toctree output. No PDF validation follow-up remains.

For reproduction with the strictly confined Mermaid CLI Snap, use a non-hidden home temporary directory before running Sphinx or `make pdf SPHINX_OPTS="--fail-on-warning --keep-going"`: `mkdir -p "$HOME/mermaid-tmp" && export TMPDIR="$HOME/mermaid-tmp"`. The Snap cannot access host `/tmp` or hidden home directories such as `$HOME/.cache`; the normal `docs/_build` output location is accessible.
