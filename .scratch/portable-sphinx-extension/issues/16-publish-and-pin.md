# 11: Publish and pin (explicit user request required)

**What to build:** The extension is committed and pushed to GitHub. The full commit hash from public `main` is obtained. The target's requirement is set to the pinned commit. Installation from that public commit is validated in a clean environment and target acceptance gates are rerun.

**Blocked by:** 10 (Target migration)

**Status:** ready-for-agent

**IMPORTANT:** This ticket requires explicit user authorization for commit and push operations.

- [x] Extension committed and pushed to `https://github.com/msuchane/sphinx-subdivided-toctree.git` (only on explicit user request)
- [x] Full 40-hex commit hash obtained from public `main` after push
- [x] Target requirement added: `sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@<FULL_40_HEX_COMMIT_SHA>`
- [x] Installation from that public GitHub commit validated in a clean environment
- [x] Target acceptance gates rerun and passing
- [x] Target migration committed/pushed (only on explicit user request)
- [x] No dependency hash refers to an unpushed or unpackageable commit
