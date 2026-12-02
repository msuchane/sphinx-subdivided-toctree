# 08: Documentation

**What to build:** `README.md` and package docs cover installation, activation, configuration, examples, compatibility, licensing, and limitations.

**Blocked by:** 03 (Bundled CSS and config)

**Status:** ready-for-agent

- [ ] Installation from GitHub, including a full-commit requirement example
- [ ] Activation instructions (`extensions = ["sphinx_subdivided_toctree"]`)
- [ ] Default `subdivided_toctree_css = True` setting documented
- [ ] A native non-root MyST `:caption:` example
- [ ] Supported caption/group behavior and fail-closed warnings explained
- [ ] Theme/builder compatibility actually exercised by CI (no untested claims)
- [ ] CSS opt-out (`subdivided_toctree_css = False`) and structural classes available to custom themes
- [ ] GPL-3.0-only licensing and provenance notice
- [ ] Limitation that conditional/transformed navigation is unsupported unless strict alignment succeeds
- [ ] No claim of arbitrary theme or toctree-transforming-extension support
