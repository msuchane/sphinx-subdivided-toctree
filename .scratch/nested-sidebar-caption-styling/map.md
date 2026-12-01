# Nested sidebar caption styling

Labels: wayfinder:map

## Destination

Choose an implementation-ready visual presentation for the injected nested captions in `unified-ubuntu-documentation`'s left navigation. The chosen presentation must make captions clearly distinguishable from links while preserving the existing item spacing, markup, navigation behavior, and light/dark theme support. Planning ends with a selected CSS treatment; production implementation is a separate step.

## Notes

- The captions are already implemented as target-local configuration in `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs`, not as a standalone Sphinx extension.
- The existing insertion markup is `<li class="toctree-caption"><p class="caption" role="heading"><span class="caption-text">…</span></p></li>`; keep it unchanged.
- Scope visual overrides to `.sidebar-tree .toctree-caption`; do not alter existing root captions or page-body captions.
- Preserve the current vertical rhythm and the existing `margin: 0` override. Explore typography, color, alignment, indentation, and optional markers rather than adding whitespace.
- The target uses `canonical_sphinx` with Furo-derived styles. Its inherited caption treatment is already smaller, bold, uppercase, and muted, so options must improve on that baseline rather than assume unstyled captions.
- Research tickets use the `research` skill and primary sources. Visual option tickets use the `prototype` skill; final selection uses `grilling` and `domain-modeling`.

## Decisions so far

- [Which comparable projects offer useful in-navigation caption patterns?](issues/01-compare-navigation-caption-patterns.md): Evidence favors Vanilla/PyData-style normal-case primary-text captions, with an optional layout-neutral left rule or RTD-like accent small caps, while preserving existing vertical metrics and markup.

## Not yet specified

None. The remaining route is research, visual comparison, and selection.

## Out of scope

- Changing caption insertion, source documents, navigation markup, or collapse behavior.
- Changing the established vertical item spacing.
- Restyling root or page-body captions.
- Migrating the target to another theme or implementing a standalone extension.
- Applying the selected production CSS during this planning effort.
