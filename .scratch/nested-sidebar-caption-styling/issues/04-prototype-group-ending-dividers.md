# How does a divider-terminated labeled toctree compare with the selected inset?

Type: prototype
Status: resolved
Blocked by: 02

## Question

Add a visual alternative to the selected revision-6 hover/focus inset in which no inset is shown and every labeled toctree instead ends with an always-visible horizontal divider. Reuse the documentation theme's existing `hr.docutils` line treatment where applicable, preserve the existing list structure and within-group spacing, and compare the result against the selected inset in light/dark themes, deeper nesting, and long-caption states. Keep the prototype in the scratch assets and present it for human comparison before the final style selection is resolved.

## Comments

### 2026-12-01 — Revision 7 ready for human comparison

Added `group-dividers` alongside the selected `group-gap-hover` variant. The alternative has no group inset: every labeled toctree ends with an always-visible `1px` horizontal rule using the theme's existing `hr.docutils` color, `var(--color-background-border)`. It retains the selected variant's softer caption color and `8px` inter-group gaps so the comparison isolates the group-boundary treatment. The rule is a pseudo-element on the last existing `<li>` in each group; no lists are wrapped, split, or restructured, and this alternative needs no hover/focus JavaScript in production.

Artifacts: [interactive prototype](../prototype/index.html?variant=group-dividers), [offline standalone prototype](../prototype/index-standalone.html?variant=group-dividers), [revision-7 comparison](../prototype/comparison-iteration-7.html), [usage and CSS notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-7.json).

Chromium 157 captured 20 states. All caption and item heights remain unchanged. Each divider capture reports `7/7` visible labeled groups with a computed `1px` divider across light/dark themes and original/long labels; the selected inset's 16 interaction states still pass. The regenerated standalone file rendered the divider variant offline with DNS resolution disabled and reported the same seven dividers and unchanged heights.

For direct review, [the side-by-side HTML preview](../prototype/preview.html) shows both live variants simultaneously, with synchronized theme/label controls and a selector for the selected inset's hover state. Chromium verified both frames and their controls offline with no JavaScript or resource-loading errors; [preview.png](../prototype/preview.png) is the validation capture.

Awaiting human visual comparison before resolving this HITL ticket or changing the final selection.

## Answer

On 2026-12-01, the user explicitly changed their selection from the revision-6 hover/focus whole-group inset to the **revision-7 group-ending horizontal dividers**, citing the divider's simpler implementation.

The current selection is the static `group-dividers` treatment: no inset, an always-visible `1px` divider in `var(--color-background-border)` after every labeled toctree, the shared softer caption color, and `8px` inter-group gaps. The target helper only needs to annotate the last existing `<li>` in each labeled group; no mouse/focus JavaScript is required.

The more complex hover/focus inset may be reconsidered later, but it is **out of scope for the current implementation-ready specification**. The remaining specification work should use only the divider treatment.

Evidence: [side-by-side preview](../prototype/preview.html), [revision-7 comparison](../prototype/comparison-iteration-7.html), [implementation notes](../prototype/README.md), and [measurements](../prototype/measurements-iteration-7.json).
