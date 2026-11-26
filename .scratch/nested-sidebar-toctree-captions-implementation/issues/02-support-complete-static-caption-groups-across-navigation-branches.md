# 02: Support complete static caption groups across navigation branches

**What to build:** The complete positive Canonical/Furo behavior: every eligible native caption appears in source order within its owning navigation submenu, including consecutive and mixed groups, descendant navigation branches, and sibling branches. Existing entries and theme behavior remain authoritative regardless of which page is current.

**Blocked by:** 01 — Show one nested sidebar caption in Canonical/Furo

**Status:** ready-for-agent

- [ ] The positive MyST fixture covers consecutive captioned toctrees with distinct entries, mixed captioned and uncaptioned groups, a child index with its own captions and a deep descendant, and a sibling branch with different captions.
- [ ] The fixture also covers direct leaves, custom entry titles, an external entry, hidden entries, titles-only output, an empty toctree, and an ordinary duplicate leaf entry without introducing intentional warnings.
- [ ] Every nonempty captioned group contributes exactly one caption-only item to its existing submenu on the root page, nested index, deep leaf, and unrelated sibling page; captions retain source order and are never deduplicated by text.
- [ ] Groups before and after uncaptioned groups align correctly, uncaptioned and empty groups receive no generated item, all open ancestor levels retain their captions, and duplicate leaf entries remain supported positionally.
- [ ] No navigation link is added, removed, moved, or duplicated; current-page classes, current-page accessibility state, expander controls, root captions, article headings, body toctrees, and native body captions remain correct.
- [ ] Caption-only items acquire no expander or current-page link semantics, and each submenu remains a single list rather than being split around captions.
- [ ] Positive HTML and dirhtml builds pass with warnings treated as errors, including correct dirhtml URLs from deeply nested pages.
- [ ] When browser tooling is available, desktop and narrow-layout checks confirm that submenu expansion controls caption and link visibility without corrupting current-page or descendant expansion behavior; unavailable checks are reported explicitly rather than claimed as passing.
