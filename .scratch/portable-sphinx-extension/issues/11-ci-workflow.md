# 06: CI workflow and version matrix

**What to build:** A GitHub Actions workflow that exercises the version matrix across Python versions, Sphinx versions, themes, and builders. Only cells that actually pass are documented.

**Blocked by:** 04 (Test fixtures)

**Status:** ready-for-agent

- [ ] Python 3.10 cell for Canonical/Furo floor where dependencies permit
- [ ] Python 3.11.5+ through current supported Python for both themes (Ulwazi requires 3.11.5+)
- [ ] Lowest and newest installable Sphinx versions within `>=7.1,<10`, with dependency-aware cells
- [ ] Both themes (Canonical/Furo and Ulwazi) exercised
- [ ] Both HTML builders (html and dirhtml) exercised
- [ ] MyST 4.0.1 cells capped at Sphinx <9 (MyST 4.0.1 requires Sphinx <9)
- [ ] A compatible newer MyST cell or direct extension-only test covers Sphinx 9 before claiming support
- [ ] Documentation lists only cells that actually pass
- [ ] Workflow file is in `.github/workflows/`
