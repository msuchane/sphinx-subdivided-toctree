# Which nested-caption treatments work in the real target navigation?

Type: prototype
Status: resolved
Blocked by: 01

## Question

Using the research findings and the target's rendered navigation, create a cheap visual comparison of a small number of genuinely different caption treatments. Include a typography-led option and explore alignment/indentation and a restrained marker or bullet where useful. Preserve the existing caption item's box dimensions and vertical spacing, keep the markup unchanged, and check light/dark themes, nested levels, and long captions. Do not edit the target repository. Present screenshots or another easily viewed artifact for human reaction, recording the asset links and trade-offs when resolving the ticket.

## Comments

### 2026-12-01 — Prototypes ready for human review

Built the three requested variants in preference order: inset rule, normal-case heading, and center alignment. The [interactive prototype](../prototype/index.html), [captured comparison](../prototype/comparison.html), [usage and CSS notes](../prototype/README.md), and [dimension reports](../prototype/measurements.json) use the real target installation HTML and CSS without modifying the target repository.

Chromium 157 captured light/dark themes with original and artificial long labels, including an expanded third-level Disk encryption group. Inset and center preserved every caption height in all states. Heading preserved every original-label height; in the long-label stress test, four visible captions became shorter (`42.16px` to `29.08px`) because normal case removed a second wrapped line, never taller.

Awaiting human visual feedback before resolving this HITL ticket or selecting a production treatment.

### 2026-12-01 — Human rejected revision 1; revision 2 ready

The user rejected the caption-only inset because it marked one item rather than its group, rejected the normal-case heading as less distinctive and removed it from consideration, and rejected plain center alignment. They requested whole-group inset explorations with gaps or colors, plus centered captions with side rules.

[Revision 2](../prototype/comparison-iteration-2.html) implements those three directions. The [updated interactive prototype](../prototype/index.html), [CSS and usage notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-2.json) are available. Whole-group prototypes simulate helper-added classes on existing `<li>` elements without changing the list structure; selecting one would require equivalent target-helper annotations. The gap variant adds `8px` only between groups. All caption and item heights remain unchanged in every revision-2 light/dark and original/long-label state. Awaiting human review of revision 2.

### 2026-12-01 — Human requested hover-only insets; revision 3 ready

The user rejected the alternating-color inset for low contrast, kept the centered side-rule option under consideration, and requested that the gapped whole-group inset appear only on hover to reduce visual noise. [Revision 3](../prototype/comparison-iteration-3.html) retains those two options. The group inset now appears only on group hover or keyboard focus; `?hover=1` provides a deterministic capture state. The [updated interactive prototype](../prototype/index.html), [implementation notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-3.json) are available.

All 12 revision-3 captures preserve caption and item heights. Resting hover-variant captures have zero active groups; hovered captures have exactly one. The flat-list implementation still requires group classes and now also a small mouse/focus event handler if selected for production. Awaiting human review of revision 3.

### 2026-12-01 — Human requested hover layering and softer contrast; revision 4 ready

The user reported that link hover backgrounds painted over the group inset and requested greyer, lower-contrast captions and rules. [Revision 4](../prototype/comparison-iteration-4.html) replaces the inset box-shadow with an absolutely positioned pseudo-element above link backgrounds and uses softer `color-mix()` colors for captions and rules in both remaining variants. The [updated interactive prototype](../prototype/index.html), [implementation notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-4.json) are available.

All 12 revision-4 captures preserve caption and item heights. Each hovered capture forces the first link's real `:hover` state while exactly one group inset is active, verifying the reported overlap case in light/dark themes with original/long labels. Awaiting human review of revision 4.

For human sharing, [the standalone prototype](../prototype/index-standalone.html) embeds all images, the favicon, and all eight Ubuntu fonts. Structural checks found no external asset dependencies, and Chromium rendered it successfully with DNS resolution disabled; see `prototype/standalone-offline.png`.

### 2026-12-01 — Human reported ancestor insets; revision 5 ready

The user reported that hovering a deeply nested item displayed one inset per menu level and asked for only the innermost inset. [Revision 5](../prototype/comparison-iteration-5.html) replaces independent per-item hover tracking with delegated sidebar mouse/focus handling that selects only the closest captioned group and clears all ancestor groups. The [updated interactive prototype](../prototype/index.html), [standalone sharing file](../prototype/index-standalone.html), [implementation notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-5.json) are updated.

All 16 revision-5 captures preserve caption and item heights. First-group hovers activate only `Tutorial`; deep Disk encryption hovers activate only the inner `How-to`, never the outer `More`. The standalone file also rendered the deep-hover state with DNS resolution disabled. Awaiting human review of revision 5.

### 2026-12-01 — Human reported gap-triggered ancestor hover; revision 6 ready

The user reported that moving into an inter-group gap activated the parent folder's inset, making nested insets blink between levels. [Revision 6](../prototype/comparison-iteration-6.html) treats hit-tested `<ul>` gap regions as neutral: they preserve the current inner group instead of selecting an ancestor. The [updated interactive prototype](../prototype/index.html), [standalone sharing file](../prototype/index-standalone.html), [implementation notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-6.json) are updated.

All 20 revision-6 captures preserve caption and item heights. The regression sequence moves from the deep Disk encryption link into the How-to/Reference gap; every gap hit target is the nested `ul`, and group 5 remains active immediately before and after the gap event. The standalone file was regenerated and rendered offline. Awaiting human review of revision 6.

## Answer

On 2026-12-01, the user explicitly selected **revision 6, the hover/focus-only whole-group inset**, as the design they want. The centered side-rule alternative is not selected.

The chosen behavior is:

- A `2px` inset covers the caption and all links in its captioned group, but appears only while that group is hovered or keyboard-focused.
- The inset is an absolutely positioned pseudo-element with `pointer-events: none`, painted above link hover backgrounds.
- Caption and rule colors use the softer grey `color-mix()` treatment from revision 4.
- Only the innermost hovered/focused group is active; ancestor group insets remain hidden.
- `0.5rem` (`8px`) gaps separate neighboring groups without changing within-group item spacing. Hit-tested `<ul>` gaps are neutral and never activate an ancestor group.
- Existing lists are not wrapped, split, or restructured. Production implementation will need group annotations on existing `<li>` elements and delegated mouse/focus handling equivalent to the prototype.

Evidence: [revision-6 comparison](../prototype/comparison-iteration-6.html), [interactive prototype](../prototype/index.html), [standalone sharing file](../prototype/index-standalone.html), [implementation notes](../prototype/README.md), and [dimension reports](../prototype/measurements-iteration-6.json). All 20 revision-6 captures preserve caption and item heights across light/dark themes, original/long labels, rest/hover/deep-hover/gap states, and the centered alternative. The standalone file also rendered offline.

## Supersession

The revision-6 selection recorded above is historical. On 2026-12-01, [How does a divider-terminated labeled toctree compare with the selected inset?](04-prototype-group-ending-dividers.md) superseded it for the current scope: the user chose the simpler group-ending horizontal divider and deferred the hover/focus inset for later consideration.
