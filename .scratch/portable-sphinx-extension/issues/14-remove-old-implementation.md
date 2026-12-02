# 09: Remove old implementation and path injection

**What to build:** `docs/_ext/submenu_captions.py` is deleted, the `sys.path.insert` in `docs/conf.py` is removed, and `docs/conf.py` uses `extensions = ["sphinx_subdivided_toctree"]`. No two import paths can select different implementations.

**Blocked by:** 04 (Test fixtures)

**Status:** ready-for-agent

- [ ] `docs/_ext/submenu_captions.py` is deleted
- [ ] `sys.path.insert` for `_ext` is removed from `docs/conf.py`
- [ ] `docs/conf.py` uses `extensions = ["sphinx_subdivided_toctree"]`
- [ ] Old `tests/test_submenu_captions.py` is renamed/replaced by the new test suite
- [ ] No remaining references to `submenu_captions` as a module path
- [ ] No two import paths can select different implementations
