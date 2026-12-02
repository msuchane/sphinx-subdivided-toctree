# 10: Target migration: validate and clean up `unified-ubuntu-documentation`

**What to build:** The target project's `docs/conf.py` uses `sphinx_subdivided_toctree`, the `_ext` path injection and local module are removed, caption-specific CSS rules are removed from `custom.css` (retaining unrelated styling), duplicated generic tests/fixtures are removed (keeping target-specific integration validation). The target builds cleanly and output matches the pre-migration baseline.

**Blocked by:** 05 (Browser checks), 06 (CI workflow), 07 (Packaging validation), 08 (Documentation), 09 (Remove old implementation)

**Status:** ready-for-agent

- [ ] `submenu_captions` replaced with `sphinx_subdivided_toctree` in target `docs/conf.py`
- [ ] `_ext` path injection removed from target `docs/conf.py`
- [ ] Local `submenu_captions.py` module removed from target
- [ ] Only caption-specific rules removed from target `docs/_static/css/custom.css`; unrelated target styling retained
- [ ] Reusable target-side fixture coverage moved into the extension; duplicated generic tests/fixtures removed from target
- [ ] Target-specific integration validation kept
- [ ] No document captions, headings, entries, or other content changed as part of extraction
- [ ] Target builds with local package: normal dirhtml and explicit HTML with `-W`
- [ ] Full LaTeX/PDF build passes
- [ ] Desktop/mobile browser checks pass
- [ ] Navigation and article output match pre-migration baseline (only intended consolidation of implementation/CSS delivery)
