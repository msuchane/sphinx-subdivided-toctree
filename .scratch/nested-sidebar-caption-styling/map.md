# Nested sidebar caption styling

Labels: wayfinder:map

## Destination

Choose an implementation-ready visual presentation for the injected nested captions in `unified-ubuntu-documentation`'s left navigation. The chosen presentation must make captions clearly distinguishable from links while preserving within-group item spacing, the existing list structure, navigation behavior, and light/dark theme support. Planning ends with a selected CSS treatment and any required class annotations or interaction handling; production implementation is a separate step.

## Notes

- The captions are already implemented as target-local configuration in `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs`, not as a standalone Sphinx extension.
- The existing insertion markup is `<li class="toctree-caption"><p class="caption" role="heading"><span class="caption-text">…</span></p></li>`. Whole-group inset prototypes add only classes to existing `<li>` elements; do not wrap, split, or restructure lists.
- Scope visual overrides to nested captions and their groups within `.sidebar-tree`; do not alter existing root captions or page-body captions.
- Preserve the current within-group vertical rhythm and the existing caption `margin: 0` override. One revised prototype explicitly adds `0.5rem` between groups to evaluate the user's gap suggestion.
- The user rejected the normal-case heading after the first visual review and the alternating-color inset after the second; neither is under consideration. The selected whole-group inset appears only on hover/focus to reduce visual noise; its latest revision paints above link hover backgrounds, uses softer grey caption/rule colors, displays only the innermost hovered/focused group inset, and treats inter-group gaps as neutral so they never activate an ancestor inset.
- The target uses `canonical_sphinx` with Furo-derived styles. Its inherited caption treatment is already smaller, bold, uppercase, and muted, so options must improve on that baseline rather than assume unstyled captions.
- Research tickets use the `research` skill and primary sources. Visual option tickets use the `prototype` skill; final selection uses `grilling` and `domain-modeling`.

## Decisions so far

- [Which comparable projects offer useful in-navigation caption patterns?](issues/01-compare-navigation-caption-patterns.md): Evidence favors Vanilla/PyData-style normal-case primary-text captions, with an optional layout-neutral left rule or RTD-like accent small caps, while preserving existing vertical metrics and markup.
- [Which nested-caption treatments work in the real target navigation?](issues/02-prototype-nested-caption-treatments.md): The user selected revision 6—a softer grey, hover/focus-only whole-group inset with `8px` neutral inter-group gaps, innermost-only activation, and no structural list changes. The centered side-rule alternative was not selected.

## Not yet specified

None. Visual comparison is complete and the user selected revision 6; only the final implementation-ready specification remains.

## Out of scope

- Changing source documents, structurally wrapping or splitting navigation lists, or changing collapse behavior.
- Changing the established within-group item spacing.
- Restyling root or page-body captions.
- Migrating the target to another theme or implementing a standalone extension.
- Applying the selected production CSS during this planning effort.
