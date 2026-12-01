# Comparable navigation caption patterns

Research date: 2026-12-01  
Ticket: `01-compare-navigation-caption-patterns.md`

## Executive finding

The most transferable patterns for the target are:

1. **Vanilla's text-only side-navigation heading:** authored (normally sentence) case, the default text color, a base-size bold heading, and no link or expander affordance. It makes a group label distinct through role and typography rather than through extra whitespace.
2. **PyData's static caption:** a semibold, normal-case caption in the primary text color, with a separate chevron only for collapsible category links. Its larger font and caption-specific margins are **not** drop-in choices for this ticket, but its color/case separation is useful.
3. **RTD's accent caption:** a small, bold, uppercase label in an accent color. This is a viable second direction if the target wants to retain small caps, but RTD's fixed 32px height, 12px top margin, and `nowrap` must not be copied.
4. **Material's navigation sections:** bold, muted, non-interactive section labels with the expander hidden when a section is always expanded. This is a useful interaction distinction, not a direct static-caption implementation: Material section labels are labels or links, not Sphinx `<p class="caption">` elements.

For the target, start with a **normal-case, higher-contrast static heading**, then compare it with a **layout-neutral left rule** and an **accented small-caps variant**. Keep the existing `margin: 0`, padding, font size, line height, and markup. Do not add chevrons, plus/minus icons, or link-like hover behavior to static captions.

## Scope, method, and limits

- The target is the local checkout at `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs`, using `canonical_sphinx`/Furo. Only nested left-navigation captions under `.sidebar-tree .toctree-caption` are in scope. Root captions, page-body captions, insertion markup, collapse behavior, and production CSS changes are out of scope.
- Evidence is from the target's local source/build files and official project repositories. Upstream links below are pinned to the revisions inspected, rather than relying on moving default branches.
- The local environment contains `canonical-sphinx 0.7.1` and `furo 2025.12.19`; the other comparison themes are not installed there. Their evidence is source-level evidence from the pinned upstream revisions, not a local rendered-theme comparison.
- This is not a browser visual test. In particular, a prototype must check long-caption wrapping, light/dark colors, and the computed caption box before accepting any typography change. No target files were edited.

Upstream revisions inspected:

| Project | Revision |
| --- | --- |
| Furo | [`4026dd510f8b4462153d02c2cdc5260390740742`](https://github.com/pradyunsg/furo/commit/4026dd510f8b4462153d02c2cdc5260390740742) |
| Canonical Sphinx | [`6aa1892f1d8a43f0946b466848cfe419e5a6cd33`](https://github.com/canonical/canonical-sphinx/commit/6aa1892f1d8a43f0946b466848cfe419e5a6cd33) |
| Sphinx RTD Theme | [`795de79c8b311592f5863a25307d85924bf52164`](https://github.com/readthedocs/sphinx_rtd_theme/commit/795de79c8b311592f5863a25307d85924bf52164) |
| PyData Sphinx Theme | [`0f5c92da0e4ef90bd9809a606a81b000b5e519d9`](https://github.com/pydata/pydata-sphinx-theme/commit/0f5c92da0e4ef90bd9809a606a81b000b5e519d9) |
| Sphinx Book Theme | [`6f935c4ef881405aa433ccfeae603278b7fe6d0f`](https://github.com/executablebooks/sphinx-book-theme/commit/6f935c4ef881405aa433ccfeae603278b7fe6d0f) |
| MkDocs Material | [`bcc3f28764178139b4cee96b9fb0c2ccd9bf2bd2`](https://github.com/squidfunk/mkdocs-material/commit/bcc3f28764178139b4cee96b9fb0c2ccd9bf2bd2) |
| Vanilla Framework | [`2f11a59bbb922a3fc764294cbf20fffc1806c686`](https://github.com/canonical/vanilla-framework/commit/2f11a59bbb922a3fc764294cbf20fffc1806c686) |

## Target baseline: Canonical/Furo

### Actual local rules and values

The target's `_static/css/custom.css` has one caption-specific rule:

```css
.sidebar-tree .toctree-caption .caption {
    margin: 0;
}
```

The local file is `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs/_static/css/custom.css` (lines 171–175). The target's generated CSS is `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs/_build/_static/styles/furo.css`; its Canonical color overrides are in `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs/_static/css/furo_colors.css`.

Furo's source rule is:

```sass
.sidebar-tree
  .caption, :not(.caption) > .caption-text
    font-size: var(--sidebar-caption-font-size)
    color: var(--color-sidebar-caption-text)
    font-weight: bold
    text-transform: uppercase
    margin: var(--sidebar-caption-space-above) 0 0 0
    padding: var(--sidebar-item-spacing-vertical) var(--sidebar-item-spacing-horizontal)
```

The target override removes the upstream `1rem` caption top margin while retaining the other inherited declarations. The relevant Furo variables resolve as follows:

| Property | Furo source value | Target-relevant result |
| --- | --- | --- |
| Caption size | `--sidebar-caption-font-size: var(--font-size--small--2)` | `--font-size--small--2: 81.25%` |
| Navigation item size | `--sidebar-item-font-size: var(--font-size--small)` | `87.5%` |
| Caption color | `--color-sidebar-caption-text: var(--color-foreground-muted)` | Canonical sets muted to `#333` light and `#CDCDCD` dark |
| Ordinary sidebar links | `--color-sidebar-link-text` | Canonical sets `#111` light and `#f7f7f7` dark |
| Caption/item horizontal padding | `--sidebar-item-spacing-horizontal` | `1rem` |
| Caption/item vertical padding | `--sidebar-item-spacing-vertical` | `0.5rem` |
| Navigation line height | `--sidebar-item-line-height` | `1rem` |
| Nested list offset | `li > ul` inline-start margin | `1rem` |

Furo's defaults before Canonical's overrides are muted `#6b6f76` light and `#81868d` dark. Canonical also supplies the Ubuntu font stack. Thus the target is **not** an unstyled-caption problem: it already has smaller, bold, uppercase, muted captions. In light mode, the caption `#333` and ordinary link `#111` are both dark; color alone is unlikely to provide a strong role distinction.

Sources: [Furo sidebar Sass](https://github.com/pradyunsg/furo/blob/4026dd510f8b4462153d02c2cdc5260390740742/src/furo/assets/styles/components/_sidebar.sass), [Furo font variables](https://github.com/pradyunsg/furo/blob/4026dd510f8b4462153d02c2cdc5260390740742/src/furo/assets/styles/variables/_fonts.scss), [Furo spacing variables](https://github.com/pradyunsg/furo/blob/4026dd510f8b4462153d02c2cdc5260390740742/src/furo/assets/styles/variables/_spacing.scss), [Furo color variables](https://github.com/pradyunsg/furo/blob/4026dd510f8b4462153d02c2cdc5260390740742/src/furo/assets/styles/variables/_colors.scss), and [Canonical's `furo_colors.css`](https://github.com/canonical/canonical-sphinx/blob/6aa1892f1d8a43f0946b466848cfe419e5a6cd33/canonical_sphinx/theme/static/furo_colors.css).

### Static captions versus collapsible items

The target insertion markup is a static `<li class="toctree-caption"><p class="caption" role="heading"><span class="caption-text">…</span></p></li>`; it is not a link or a collapse control. Furo's separate collapsible-item CSS positions a `label` at the inline-end, gives it `width: var(--sidebar-expander-width)`, hides descendant lists until `.toctree-checkbox:checked`, and rotates the icon. The caption rule itself supplies no bullet or marker. Nested lists use `list-style: none` and add the `1rem` inline-start offset.

**Design implication:** preserve the existing nested-list alignment and do not borrow Furo's chevron/checkbox affordance for a static caption. A static text treatment or a non-interactive decorative rule is the appropriate comparison.

Source: [Furo sidebar structure and toggle rules](https://github.com/pradyunsg/furo/blob/4026dd510f8b4462153d02c2cdc5260390740742/src/furo/assets/styles/components/_sidebar.sass).

## Comparison at a glance

| Project | Static/group-label treatment | Typography, color, capitalization | Alignment, markers, spacing | What transfers safely |
| --- | --- | --- | --- | --- |
| **Canonical/Furo target** | Static `p.caption`; separate checkbox/label for collapsible links | `81.25%`, bold, uppercase; Canonical muted `#333`/`#CDCDCD` | Existing target `margin: 0`; `0.5rem 1rem` padding; nested `ul` offset `1rem`; no caption marker | Baseline and constraints; do not merely repeat existing small-caps styling |
| **Sphinx RTD Theme** | Static `p.caption`; JS adds expand buttons to category **links**, not captions | `85%`, bold, uppercase, `#55a5d9` | `32px` height/line height, `12px` top margin, `0 1.618em` padding; plus/minus-square expand markers | Accent color and small-caps direction only; reject fixed height/margin/`nowrap` |
| **PyData Sphinx Theme** | Static `p.caption`; category links use separate `<details>/<summary>` chevrons | `600`, normal authored case, primary text color; `0.9rem` desktop/`1.1rem` mobile | Caption margins `1.25rem 0 .5rem`; nested lists `1rem`; links `.25rem .65rem`; 30px toggle | Normal case and stronger text color; do not import its margins or larger type without a box check |
| **Sphinx Book Theme** | Reuses PyData's sidebar generator and caption treatment | No independent sidebar-caption typography; article-only `p.caption` color is separate | Sidebar layout padding is `1rem`; PyData supplies caption/collapse rules | Confirms the PyData pattern; no third independent caption model |
| **MkDocs Material** | Navigation **section labels** (labels or links), not Sphinx static captions | `14px/1.3`; section labels `700`; muted light/dark foreground; authored case | `12px` list inset; section margins `1.25em 0`; non-index section labels hide icon and disable pointer events; ordinary nested categories have an 18px chevron | Remove interaction affordances from static labels and use weight/color; do not copy section margins or markup |
| **Canonical/Vanilla** | Explicit text-only `.p-side-navigation__heading`; separate linked-heading and accordion variants | Base `1rem`, bold token `550`, default text color, authored case | `.25rem` vertical and `1rem` right padding; grid-based left inset (`1rem` small/`1.5rem` default); nested multipliers; no heading marker, accordion chevron separate | Strong static-heading semantics, normal case, default text color, and alignment discipline |

## Evidence by comparable project

### Sphinx RTD Theme

The source Sass defines `header, p.caption` inside `.wy-menu-vertical` with:

```sass
color: $nav-caption
height: $base-font-size * 2
line-height: $base-font-size * 2
padding: 0 $gutter
margin: ($base-line-height / 2) 0 0 0
display: block
font-weight: bold
text-transform: uppercase
font-size: 85%
white-space: nowrap
```

The compiled official CSS resolves the important values to `color: #55a5d9`, `height: 32px`, `line-height: 32px`, `padding: 0 1.618em`, `margin: 12px 0 0`, `font-size: 85%`, and `white-space: nowrap`. `$nav-caption` is `lighten($blue, 15%)` in the source variables. Ordinary links are `90%` with `18px` line height and `.4045em 1.618em` padding; deeper levels increase inline padding by level.

The expander is a `button.toctree-expand`: the source uses plus-square-o for a closed item and minus-square-o for an open item, with `margin-left: -1.2em` and `line-height: 18px`. The theme JavaScript adds those buttons to anchors that have sibling nested lists. This is a category-link control, not a static caption marker.

**Transferable idea:** the accent color makes a small uppercase label visibly different from ordinary links. **Constraints:** the fixed height, extra top margin, and `nowrap` would change the target's vertical rhythm or wrapping behavior, so only the color/case idea is suitable for a prototype.

Sources: [RTD navigation Sass](https://github.com/readthedocs/sphinx_rtd_theme/blob/795de79c8b311592f5863a25307d85924bf52164/src/sass/_theme_layout.sass), [RTD navigation variables](https://github.com/readthedocs/sphinx_rtd_theme/blob/795de79c8b311592f5863a25307d85924bf52164/src/sass/_theme_variables.sass), [compiled RTD CSS](https://github.com/readthedocs/sphinx_rtd_theme/blob/795de79c8b311592f5863a25307d85924bf52164/sphinx_rtd_theme/static/css/theme.css), and [RTD navigation JavaScript](https://github.com/readthedocs/sphinx_rtd_theme/blob/795de79c8b311592f5863a25307d85924bf52164/src/theme.js).

### PyData Sphinx Theme

PyData has a direct static-caption selector:

```scss
nav.bd-links {
  ul {
    display: block;
    list-style: none;

    ul {
      padding: 0 0 0 1rem;
    }
  }

  li > a {
    display: block;
    padding: $toc-item-padding-y 0.65rem; // .25rem .65rem
  }

  p.caption {
    font-weight: var(--pst-sidebar-header-font-weight); // 600
    position: relative;
    margin-top: 1.25rem;
    margin-bottom: 0.5rem;
    color: var(--pst-color-text-base);
    font-size: var(--pst-sidebar-font-size-mobile); // 1.1rem

    @include media-breakpoint-up($breakpoint-sidebar-primary) {
      font-size: var(--pst-sidebar-font-size); // .9rem
    }
  }
}
```

There is no `text-transform` declaration in this caption rule, so the authored capitalization remains. The color token resolves to `#222832` in light mode and `#ced6dd` in dark mode. The caption has no bullet; list markers are removed and nested lists receive `1rem` inline-start padding.

PyData's own test fixture makes the static/collapsible distinction concrete: a caption is `<p class="caption" role="heading" aria-level="2">…</p>` followed by a list, while a category with children has an `<a class="reference internal">` and a sibling `<details><summary>` containing `.toctree-toggle` and `fa-chevron-down`. The toggle is a `30px` square; its chevron is `.75rem` (or `1rem` for the level-0 case), rotating `180deg` when open. A collapse-related rule also reserves inline-end space and adds `.25rem` top padding to `.reference`/`.caption` under `li.has-children`; that is not a reason to add spacing to the target's static captions.

**Transferable idea:** normal-case, semibold, primary-text captions are visibly different from muted small links without needing an icon. **Constraints:** PyData's `1.25rem`/`.5rem` caption margins and `0.9rem`/`1.1rem` sizing are part of a different rhythm; borrow the role/color/case separation, not those box metrics.

Sources: [PyData primary-sidebar Sass](https://github.com/pydata/pydata-sphinx-theme/blob/0f5c92da0e4ef90bd9809a606a81b000b5e519d9/src/pydata_sphinx_theme/assets/styles/sections/_sidebar-primary.scss), [PyData font variables](https://github.com/pydata/pydata-sphinx-theme/blob/0f5c92da0e4ef90bd9809a606a81b000b5e519d9/src/pydata_sphinx_theme/assets/styles/variables/_fonts.scss), [PyData color variables](https://github.com/pydata/pydata-sphinx-theme/blob/0f5c92da0e4ef90bd9809a606a81b000b5e519d9/src/pydata_sphinx_theme/assets/styles/variables/_color.scss), and [PyData caption test fixture](https://github.com/pydata/pydata-sphinx-theme/blob/0f5c92da0e4ef90bd9809a606a81b000b5e519d9/tests/test_build/test_sidebars_captions.html).

### Sphinx Book Theme

Sphinx Book Theme's `sbt-sidebar-nav.html` calls `generate_toctree_html` inside `nav.bd-links.bd-docs-nav`, the same navigation family used by PyData. Its `_sidebar-primary.scss` changes layout (including `padding: 1rem`) but has no sidebar-caption selector. Its additional `p.caption` rule is scoped to `.bd-article-container`, so it affects article content, not the left navigation.

Accordingly, Book Theme is evidence of **PyData inheritance**, not a separate visual caption system. Its useful lesson is to keep the caption treatment in the navigation layer and avoid accidentally applying article-caption rules to the sidebar.

Sources: [Book sidebar navigation template](https://github.com/executablebooks/sphinx-book-theme/blob/6f935c4ef881405aa433ccfeae603278b7fe6d0f/src/sphinx_book_theme/theme/sphinx_book_theme/components/sbt-sidebar-nav.html), [Book primary-sidebar Sass](https://github.com/executablebooks/sphinx-book-theme/blob/6f935c4ef881405aa433ccfeae603278b7fe6d0f/src/sphinx_book_theme/assets/styles/sections/_sidebar-primary.scss), and [Book article typography](https://github.com/executablebooks/sphinx-book-theme/blob/6f935c4ef881405aa433ccfeae603278b7fe6d0f/src/sphinx_book_theme/assets/styles/base/_typography.scss).

### MkDocs Material

Material's closest analogue is a **navigation section**, enabled by its navigation-sections behavior, rather than a Sphinx static caption. The navigation base is `14px` with `1.3` line height and `list-style: none`. On wide screens, primary lists use `padding-inline-start: 12px`; section items use `margin: 1.25em 0`.

The relevant section treatment is:

```scss
.md-nav__item--section {
  > .md-nav__link {
    font-weight: 700;

    &[for] {
      color: var(--md-default-fg-color--light);
    }

    &:not(.md-nav__container) {
      pointer-events: none;
    }

    > [for], .md-icon {
      display: none;
    }
  }

  > .md-nav {
    margin-inline-start: -12px;
  }
}
```

The muted token is `hsla(0, 0%, 0%, 0.54)` in the default light scheme and `hsla(var(--md-hue), 15%, 90%, 0.56)` in slate. No uppercase transformation is applied. The section's negative nested-list offset aligns child items with the section label; ordinary links have an `8px` flex gap and `.625em` top margin.

The template shows why this is not a static-caption equivalent: a section without an index uses a `<label class="md-nav__link">`; a section with an index uses a real `<a>` plus a separate label for expansion. Ordinary nested categories have an 18px chevron that rotates `90deg` when checked. Non-index section labels hide the icon and disable pointer events; they are not presented as collapsible category links.

**Transferable idea:** make static labels bold/muted and remove any implication that they are expandable or navigable. **Constraints:** Material's section margins, label/checkbox model, and negative offsets should not be imported into the target.

Sources: [Material navigation Sass](https://github.com/squidfunk/mkdocs-material/blob/bcc3f28764178139b4cee96b9fb0c2ccd9bf2bd2/src/templates/assets/stylesheets/main/components/_nav.scss), [Material navigation-item template](https://github.com/squidfunk/mkdocs-material/blob/bcc3f28764178139b4cee96b9fb0c2ccd9bf2bd2/src/templates/partials/nav-item.html), [Material light colors](https://github.com/squidfunk/mkdocs-material/blob/bcc3f28764178139b4cee96b9fb0c2ccd9bf2bd2/src/templates/assets/stylesheets/main/_colors.scss), and [Material dark scheme](https://github.com/squidfunk/mkdocs-material/blob/bcc3f28764178139b4cee96b9fb0c2ccd9bf2bd2/src/templates/assets/stylesheets/palette/_scheme.scss).

### Canonical/Vanilla Framework

Vanilla explicitly separates three cases in its side-navigation source:

- `.p-side-navigation__heading`: a **text-only** group heading.
- `.p-side-navigation__heading--linked`: a heading containing a link.
- `.p-side-navigation__accordion-button`: an interactive accordion control.

The static heading extends `%side-navigation__heading`, which in turn extends the common text styles and `%bold`, sets `display: block`, `font-size: map-get($base-font-sizes, base)`, `margin: 0`, and `max-width: none`. The base font size is `1rem`; Vanilla's `$font-weight-bold` is `550`. The heading is given the default theme text color, not the inactive-link color. No uppercase transformation or heading bullet is added.

The shared text treatment supplies `padding-top` and `padding-bottom` of `$spv--x-small` (`.25rem`), `padding-right` of `$sph--large` (`1rem`), and grid-based left spacing. With the default settings, the grid margin is `1rem` on small screens and `1.5rem` at the default breakpoint. Nested levels multiply that left spacing by `2`, `3`, and `4`; this is an alignment system, not an extra caption-specific vertical gap.

The accordion variant is deliberately different: its `::before` is a chevron, with a rotated state for `aria-expanded="false"`, and the expandable variant reserves `3rem` on the inline-end for a separate expand button. Vanilla's group lists also have an optional pseudo-border separator; that separator and its associated spacing should not be copied into this ticket.

**Transferable idea:** a static heading can use the default text color, normal authored case, and bold typography while sharing the navigation's alignment. Linked headings and accordion buttons remain separate visual/semantic roles. This is the strongest Canonical-native comparison for the target.

Sources: [Vanilla side-navigation Sass](https://github.com/canonical/vanilla-framework/blob/2f11a59bbb922a3fc764294cbf20fffc1806c686/scss/_patterns_side-navigation.scss), [Vanilla expandable side navigation](https://github.com/canonical/vanilla-framework/blob/2f11a59bbb922a3fc764294cbf20fffc1806c686/scss/_patterns_side-navigation-expandable.scss), [Vanilla spacing settings](https://github.com/canonical/vanilla-framework/blob/2f11a59bbb922a3fc764294cbf20fffc1806c686/scss/_settings_spacing.scss), [Vanilla grid settings](https://github.com/canonical/vanilla-framework/blob/2f11a59bbb922a3fc764294cbf20fffc1806c686/scss/_settings_grid.scss), and [Vanilla font settings](https://github.com/canonical/vanilla-framework/blob/2f11a59bbb922a3fc764294cbf20fffc1806c686/scss/_settings_font.scss).

## Prototype recommendations

These are **research options, not applied production CSS**. Each is scoped to the requested nested captions and retains the target's existing `margin: 0`, padding, font size, line height, and markup. None adds vertical border, margin, padding, fixed height, a chevron, or a new element.

### Option 1 — Vanilla/PyData-inspired static heading (first prototype)

Use the primary foreground color and authored case while retaining Furo's existing bold weight and size:

```css
.sidebar-tree .toctree-caption .caption {
    margin: 0; /* retain the existing target override */
    color: var(--color-foreground-primary);
    text-transform: none;
}
```

**Why:** Vanilla uses default-color, bold, text-only headings; PyData uses primary-text, semibold, normal-case captions. This changes the role signal without adding whitespace or an interaction affordance. It also avoids making the caption blue like a link.

**Check:** compare light/dark contrast and long captions. Removing uppercase can change text width and therefore wrapping; do not add `nowrap`, and reject or adjust the option if it changes the intended line count/box height.

### Option 2 — Layout-neutral section rule (safest box-metric variant)

Keep the existing typography and add a quiet, non-interactive inline-start rule with an inset shadow rather than a border or pseudo-element that participates in layout:

```css
.sidebar-tree .toctree-caption .caption {
    margin: 0; /* retain the existing target override */
    color: var(--color-foreground-primary);
    box-shadow: inset 2px 0 0 var(--color-foreground-border);
}
```

**Why:** a static rule supplies a group marker without a bullet, plus/minus, or chevron, and `box-shadow` does not change the caption's box metrics or text alignment. Using the foreground border token avoids reusing the target's current-page brand bar as a caption signal. This can be combined with Option 1's `text-transform: none` after the first comparison.

**Check:** verify the rule is visible but not confused with the current-page indicator in both themes. Keep the existing caption padding; do not compensate with vertical padding or margins.

### Option 3 — RTD-inspired accented small caps (alternative direction)

Retain the existing uppercase/bold/smaller treatment, but test an accent color and a small horizontal tracking change:

```css
.sidebar-tree .toctree-caption .caption {
    margin: 0; /* retain the existing target override */
    color: var(--color-brand-content);
    letter-spacing: 0.04em;
}
```

**Why:** RTD demonstrates the effectiveness of an accent-colored `85%` bold uppercase caption. The target already has the uppercase/bold/small foundation, so this is a comparatively small visual change.

**Check:** `--color-brand-content` is also a link-related Canonical token (`#06C` light/`#69C` dark), so this option may make a static caption look clickable. It should lose to Option 1 or 2 if that ambiguity appears. Letter spacing can also change wrapping; it is horizontal-only in CSS but still requires a long-caption check. Do not copy RTD's `32px` height, `12px` top margin, or `white-space: nowrap`.

### Patterns explicitly not recommended as-is

- **PyData's `1.25rem` top/`.5rem` bottom margins, larger responsive font sizes, or collapse-related padding:** they alter the target's established rhythm.
- **RTD's fixed height/line height, top margin, and `nowrap`:** they directly conflict with the box/wrapping constraint.
- **Material's section margins, negative nested offsets, checkbox/label markup, or icon behavior:** these belong to a different navigation model.
- **Vanilla's accordion chevron, expandable-button padding, or group separator spacing:** those communicate interaction or change spacing, neither of which is wanted for a static caption.
- **A larger caption font as the first experiment:** it can change the line box and wrapping. If later tested, it needs a separate computed-box comparison and must not be assumed to preserve the current metrics.

## Bottom line

Prototype **Option 1** first, **Option 2** as the low-risk marker alternative, and **Option 3** only if small caps are preferred. The comparison does not support adding whitespace or collapse-like markers to the target's static nested captions. The strongest evidence-backed distinction is normal-case/default-or-primary text plus a clear non-interactive presentation, with an optional layout-neutral rule for additional separation.
