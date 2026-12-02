# 02: Core extension: move strict implementation and reconcile group-end markers

**What to build:** The strict `submenu_captions.py` logic lives in `src/sphinx_subdivided_toctree/__init__.py` with warning namespaces renamed to `subdivided_toctree`. After alignment succeeds, `submenu-caption-group-end` is added to the last direct `<li>` of every nonempty captioned group. Failure paths return the original fragment unchanged (no captions, no markers). The extension is activatable via `extensions = ["sphinx_subdivided_toctree"]`.

**Blocked by:** 01 (Package scaffolding)

**Status:** ready-for-agent

- [ ] Priority-400 `html-page-context` wrapper around the pre-theme `toctree()` callable is preserved
- [ ] Delegation unless `titles_only is True`, including correct positional index `args[2]`, and exactly one original call for navigation-shaped calls
- [ ] Source groups come from raw `env.tocs` nodes, including uncaptioned groups for positional alignment and hidden-group handling
- [ ] Direct-link submenu lookup, internal-link matching, external URLs, custom titles, duplicate leaf entries, and builder-generated relative URLs all work
- [ ] Fail-closed behavior with actionable warnings for ambiguous inclusion, missing direct lists, unequal entry counts, and positional mismatches
- [ ] Warning type/subtype namespaces renamed from `submenu_captions` to `subdivided_toctree` while retaining actionable messages
- [ ] After alignment succeeds and before inserting captions, `submenu-caption-group-end` is added to the last existing direct `<li>` of every nonempty captioned group
- [ ] All existing classes are preserved on marked items
- [ ] Empty and uncaptioned groups receive no marker
- [ ] Failure paths add neither captions nor markers and return the original fragment unchanged
- [ ] Native caption-only markup, source ordering, no caption deduplication, no list splitting, unchanged root captions, article bodies, breadcrumbs, current-page state, and non-HTML output
- [ ] Extension activates via `extensions = ["sphinx_subdivided_toctree"]`
- [ ] `setup()` returns `parallel_read_safe` and `parallel_write_safe`
