# What exact CSS and validation should the bundled divider treatment require?

Type: research
Status: resolved
Blocked by: 02

## Question

Consolidate the selected Canonical/Furo production CSS and the basic Ulwazi prototype into an implementation-ready styling and validation contract. Specify the packaged selectors, group-end marker behavior, caption spacing/color, divider geometry, light/dark variables, and the effect of `subdivided_toctree_css = False`. Preserve existing list structure and within-group spacing; exclude the hover/focus inset.

Use the actual target CSS, current fixture DOM, installed theme sources, and [the Ulwazi investigation](../research/ulwazi-investigation/REPORT.md) as evidence. Identify which prototype rules are justified and which require adjustment or browser confirmation. Define fixture assertions and desktop/mobile browser checks for adjacent groups, nested groups, long captions, current/hover states, and light/dark mode. Do not implement production changes.

## Answer

Package the Canonical/Furo production rules from `unified-ubuntu-documentation/docs/_static/css/custom.css` lines 171–196 as-is, and ship the basic Ulwazi adaptation from ticket 02 with `left: 1.1875rem`, `right: 0`, and `var(--vf-color-border-low-contrast)`. Both use the `submenu-caption-group-end` marker on the last existing `<li>` of every nonempty captioned group and draw a `1px` pseudo-element divider. The hover/focus inset is excluded. `subdivided_toctree_css = False` suppresses all bundled CSS while leaving caption insertion, warnings, and structural classes untouched.

The Canonical/Furo rules are production-proven. The Ulwazi rules are a justified starting point but need browser confirmation for nested-group alignment, long captions, current/hover interaction, and mobile drawer behavior. The earlier prototype did not run browser checks; its report lists them as outstanding.

Evidence: [research findings](../research/04-divider-css-and-validation.md).
