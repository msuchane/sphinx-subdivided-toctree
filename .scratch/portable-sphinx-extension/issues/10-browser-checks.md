# 05: Browser checks for both themes

**What to build:** Chromium checks run against dirhtml for both Canonical/Furo and Ulwazi at desktop and mobile sizes. Covers dividers, alignment, wrapping, colors, interaction states, expansion, and CSS-disabled output.

**Blocked by:** 04 (Test fixtures)

**Status:** ready-for-agent

- [ ] Adjacent caption groups show visible 1px dividers
- [ ] Nested-group alignment works, including the fixed Ulwazi left inset (`1.1875rem`)
- [ ] Long captions, wrapping, overflow, and divider overlap are handled correctly
- [ ] Light/dark divider colors render correctly
- [ ] Current-page indicators, hover backgrounds, and focus outlines work
- [ ] Collapsed/manual/descendant expansion, ancestor captions, controls, and mobile drawer behavior work
- [ ] CSS-disabled output retains native theme presentation without bundled divider rules
- [ ] Checks run at desktop and narrow/mobile sizes
- [ ] Checks run against dirhtml builder for both themes
- [ ] If browser tooling is unavailable, skipped checks and manual follow-up are reported explicitly
