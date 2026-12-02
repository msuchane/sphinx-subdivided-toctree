# How should adjacent caption groups be separated in Ulwazi?

Type: prototype
Status: resolved
Blocked by:

## Question

Determine whether Ulwazi 1.0.3 already renders a divider between adjacent captioned toctrees. If it does not, assess a basic adaptation of the selected Canonical/Furo group-ending divider without introducing the deferred inset treatment.

## Answer

Ulwazi 1.0.3 provides no native visual divider between adjacent captioned groups. It supplies caption typography and whitespace, while its native `ul::after` rule applies to an entire list rather than individual caption groups.

Include a basic Ulwazi divider treatment in the bundled CSS. Reuse the `submenu-caption-group-end` marker on the last existing item of every nonempty captioned group and draw a `1px` pseudo-element using `var(--vf-color-border-low-contrast)`. Start with the prototype's `.p-side-navigation--raw-html li.submenu-caption-group-end::after` selector, `left: 1.1875rem`, and `right: 0`; `.p-side-navigation__item` already supplies the positioning context.

Treat this as a starting point, not completed visual validation. Implementation must check adjacent groups, nested alignment, long captions, light/dark mode, hover/current-page interaction, and desktop/mobile navigation. Refine the basic treatment when the user tests it with Ulwazi if necessary. Do not add the hover/focus inset.

Evidence: [Ulwazi investigation](../research/ulwazi-investigation/REPORT.md) and [prototype CSS](../research/ulwazi-investigation/prototype-divider.css). The investigation built and inspected the fixture and DOM; its report explicitly leaves browser checks outstanding.
