# Which approach should the specification select?

Type: grilling
Status: resolved
Blocked by: 01, 02

## Question

With the native/theme and existing-extension findings available, choose the least invasive approach that satisfies the contextual left-sidebar caption requirements. Compare native Sphinx usage, target-project theme customization, configuration or composition of existing extensions, a new standalone extension, and an upstream change where relevant. Settle the required authoring experience, representative migration scope, HTML/PDF acceptance criteria, and maintenance trade-offs sufficiently to produce an implementation-ready specification.

## Answer

Select a target-local, HTML-only `html-page-context` wrapper around Sphinx's `toctree()` callable, running before Furo or Ulwazi and requiring no theme template override. Native non-root `:caption:` values become static caption-only items in every eligible navigation submenu, independent of the current page; submenu expansion alone controls visibility. Existing headings, body captions, links, root captions, and PDF behavior remain unchanged. Unsafe entry alignment fails closed with an actionable warning.

The representative migration adds five captions to `docs/installation/index.md` on target branch `submenu-captions`. Validation covers HTML, dirhtml, PDF, browser behavior, and a lightweight Ulwazi 1.0.3 fixture when practical, with explicit warnings and manual follow-up for unavailable tooling.

The [implementation-ready specification](../spec.md) records the algorithm, exact migration, test matrix, maintenance policy, and non-goals. It passed independent review after corrections to its positive and negative test fixtures. No production implementation or target builds were performed.
