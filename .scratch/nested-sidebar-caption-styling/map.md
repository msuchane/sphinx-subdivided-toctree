# Nested sidebar caption styling

Labels: wayfinder:map

## Destination

Choose an implementation-ready visual presentation for the injected nested captions in `unified-ubuntu-documentation`'s left navigation. The chosen presentation must make captions clearly distinguishable from links while preserving within-group item spacing, the existing list structure, navigation behavior, and light/dark theme support. Planning ends with a selected CSS treatment and any required class annotations or interaction handling; production implementation is a separate step.

## Notes

- The captions are already implemented as target-local configuration in `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs`, not as a standalone Sphinx extension.
- The existing insertion markup is `<li class="toctree-caption"><p class="caption" role="heading"><span class="caption-text">…</span></p></li>`. Prototypes add only classes to existing `<li>` elements; do not wrap, split, or restructure lists.
- Scope visual overrides to nested captions and their groups within `.sidebar-tree`; do not alter existing root captions or page-body captions.
- Preserve the current within-group vertical rhythm and the existing caption `margin: 0` override. One revised prototype explicitly adds `0.5rem` between groups to evaluate the user's gap suggestion.
- The user rejected the normal-case heading after the first visual review and the alternating-color inset after the second. After initially selecting the hover/focus whole-group inset, the user changed selection on implementation-cost grounds to the static group-ending horizontal divider. The current selection is recorded in Decisions so far; do not revive the deferred inset within this effort.
- The target uses `canonical_sphinx` with Furo-derived styles. Its inherited caption treatment is already smaller, bold, uppercase, and muted, so options must improve on that baseline rather than assume unstyled captions.
- Research tickets use the `research` skill and primary sources. Visual option tickets use the `prototype` skill; final selection uses `grilling` and `domain-modeling`.

## Decisions so far

- [Which comparable projects offer useful in-navigation caption patterns?](issues/01-compare-navigation-caption-patterns.md): Evidence favors Vanilla/PyData-style normal-case primary-text captions, with an optional layout-neutral left rule or RTD-like accent small caps, while preserving existing vertical metrics and markup.
- [Which nested-caption treatments work in the real target navigation?](issues/02-prototype-nested-caption-treatments.md): The user initially selected revision 6—a softer grey, hover/focus-only whole-group inset with `8px` neutral inter-group gaps, innermost-only activation, and no structural list changes. The centered side-rule alternative was not selected.
- [How does a divider-terminated labeled toctree compare with the selected inset?](issues/04-prototype-group-ending-dividers.md): The user changed selection to the simpler, always-visible group-ending horizontal divider; the hover/focus inset is deferred and out of scope for the current implementation.

## Not yet specified

None.

## Out of scope

- Changing source documents, structurally wrapping or splitting navigation lists, or changing collapse behavior.
- Changing the established within-group item spacing.
- Restyling root or page-body captions.
- Migrating the target to another theme or implementing a standalone extension.
- Applying the selected production CSS during this planning effort.
- The hover/focus whole-group inset and its delegated mouse/focus handling. The user deferred this more complex treatment for later consideration; it is not part of the current implementation. See [How does a divider-terminated labeled toctree compare with the selected inset?](issues/04-prototype-group-ending-dividers.md).
