# 08: Documentation

**What to build:** `README.md` and package docs cover installation, activation, configuration, examples, compatibility, licensing, and limitations.

**Blocked by:** 03 (Bundled CSS and config)

**Status:** ready-for-agent

- [x] Installation from GitHub, including a full-commit requirement example
- [x] Activation instructions (`extensions = ["sphinx_subdivided_toctree"]`)
- [x] Default `subdivided_toctree_css = True` setting documented
- [x] A native non-root MyST `:caption:` example
- [x] Supported caption/group behavior and fail-closed warnings explained
- [x] Theme/builder compatibility actually exercised by CI (no untested claims)
- [x] CSS opt-out (`subdivided_toctree_css = False`) and structural classes available to custom themes
- [x] GPL-3.0-only licensing and provenance notice
- [x] Limitation that conditional/transformed navigation is unsupported unless strict alignment succeeds
- [x] No claim of arbitrary theme or toctree-transforming-extension support
