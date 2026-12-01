# Throwaway nested-caption prototypes

Prototypes of the real `unified-ubuntu-documentation` installation navigation, switchable via `?variant=` on a generated copy of the rendered page. The target repository is not modified.

## Latest: revision 7

Open **`index.html`** in a browser. The floating bar supports previous/next arrows (including keyboard left/right), light/dark mode, and original/long labels.

For offline sharing, use **`index-standalone.html`** (about 1.6 MB). It embeds all images, the favicon, and all eight Ubuntu WOFF2 fonts as data URIs; no server, sibling assets, or network access are needed. `standalone-offline.png` is a validation capture of the divider variant made with DNS resolution disabled.

For a single page showing both variants at once, open **`preview.html`**. It places two live offline prototypes side by side, synchronizes light/dark themes and original/long labels, and offers rest, first-group-hover, and deep-group-hover states for the deferred inset. `preview.png` is its offline validation capture.

The current selection is **`group-dividers`**. Both variants remain available for comparison:

- `index.html?variant=group-gap-hover` — the deferred whole-group inset with `0.5rem` inter-group gaps, shown only while the group is hovered or keyboard-focused
- `index.html?variant=group-dividers` — **selected**: no inset; an always-visible horizontal divider ends every labeled toctree group, with the same caption color and inter-group gaps

For deterministic hovered previews of the deferred inset variant, use `index.html?variant=group-gap-hover&hover=1` for the first group or `index.html?variant=group-gap-hover&hover=deep` for a deeply nested item. Open **`comparison-iteration-7.html`** for the selected variant's resting, first-group-hover, deep-hover, and inter-group-gap captures alongside divider captures in light/dark mode with original/long labels. Full-page light-mode captures are in `screenshots-iteration-7/full-*.png`.

Revision 7 reuses the theme's `hr.docutils` line color and thickness: `1px` in `var(--color-background-border)`. The divider is inset horizontally to align with the navigation text, but there is no vertical group inset. The theme rule's `2rem` vertical margins are deliberately not reused, preserving the navigation's existing rhythm. Earlier artifacts remain available:

- Revision 1: `comparison-iteration-1.html`, `measurements.json`, `screenshots/`
- Revision 2: `comparison-iteration-2.html`, `measurements-iteration-2.json`, `screenshots-iteration-2/`
- Revision 3: `comparison-iteration-3.html`, `measurements-iteration-3.json`, `screenshots-iteration-3/`
- Revision 4: `comparison-iteration-4.html`, `measurements-iteration-4.json`, `screenshots-iteration-4/`
- Revision 5: `comparison-iteration-5.html`, `measurements-iteration-5.json`, `screenshots-iteration-5/`
- Revision 6: `comparison-iteration-6.html`, `measurements-iteration-6.json`, `screenshots-iteration-6/`

### Implementation caveats

The current navigation is a flat list: a caption `<li>` is followed by its link `<li>` elements, then the next caption. CSS cannot reliably select “all siblings until the next caption,” nor can it apply group-wide hover without a group container. The prototype therefore:

1. Adds `prototype-caption-group` and a unique `data-prototype-group` value to each **existing** `<li>` in a labeled group. It also adds `prototype-caption-group-end` to the last existing `<li>` in each group.
2. For the deferred inset, uses delegated `mouseover`/`mouseleave` and `focusin`/`focusout` handlers on the sidebar to select the closest annotated group, clear every other group, and toggle `prototype-group-hover` only on members of that innermost group. A `mouseover` whose hit target is a `<ul>` is treated as a neutral list gap and leaves the current group unchanged.
3. For the divider alternative, uses only the group-end annotation and CSS. Production would not need the inset's mouse/focus event handler.

Neither variant wraps, splits, or restructures any lists. The deferred inset requires equivalent group annotations and event handling in the target; the selected divider requires only a group-end class on the appropriate existing `<li>` elements.

### Candidate CSS

```css
/* Shared softer caption color */
body[data-prototype-variant="group-gap-hover"],
body[data-prototype-variant="group-dividers"] {
    --prototype-caption-color: color-mix(
        in srgb,
        var(--color-sidebar-caption-text) 85%,
        var(--color-sidebar-background)
    );
    --prototype-rule-color: color-mix(
        in srgb,
        var(--color-foreground-border) 70%,
        var(--color-sidebar-background)
    );
}
body[data-prototype-variant="group-gap-hover"] .sidebar-tree .toctree-caption .caption,
body[data-prototype-variant="group-dividers"] .sidebar-tree .toctree-caption .caption {
    color: var(--prototype-caption-color);
}
body[data-prototype-variant="group-gap-hover"] .sidebar-tree li.toctree-caption.prototype-caption-group:not(:first-child),
body[data-prototype-variant="group-dividers"] .sidebar-tree li.toctree-caption.prototype-caption-group:not(:first-child) {
    margin-top: var(--sidebar-item-spacing-vertical);
}

/* 1. Deferred hover/focus-only whole-group inset */
body[data-prototype-variant="group-gap-hover"] .sidebar-tree li.prototype-caption-group.prototype-group-hover::after {
    background: var(--prototype-rule-color);
    bottom: 0;
    content: "";
    left: 0;
    pointer-events: none;
    position: absolute;
    top: 0;
    width: 2px;
    z-index: 1;
}

/* 2. Selected always-visible group-ending divider; no inset */
body[data-prototype-variant="group-dividers"] .sidebar-tree li.prototype-caption-group-end::after {
    background-color: var(--color-background-border);
    bottom: 0;
    content: "";
    height: 1px;
    left: var(--sidebar-item-spacing-horizontal);
    pointer-events: none;
    position: absolute;
    right: var(--sidebar-item-spacing-horizontal);
    z-index: 1;
}
```

Both absolutely positioned pseudo-elements use `pointer-events: none`, do not affect layout, and paint above link hover backgrounds. The divider's `background-color` and `height` match `hr.docutils`; its horizontal offsets align it with the navigation text.

Both candidates retain the target's existing caption `margin: 0` override, padding, font size, line height, list structure, and collapse behavior. They deliberately retain spacing **between** groups, never between a group's ordinary links.

## Measured results

Chromium 157 captured 20 revision-7 states: the deferred hover variant in light/dark mode with original/long labels at rest, with the first group hovered, with a deeply nested Disk encryption link hovered, and after moving from that link into the How-to/Reference gap; plus the selected divider variant in light/dark mode with original/long labels. First/deep hovers force the corresponding link's real `:hover` state. Gap captures record the hit-tested element and active groups immediately before and after the gap event. See `measurements-iteration-7.json` for dimensions and interaction state.

| Variant | Caption and item heights | Additional spacing | Variant-specific check |
| --- | --- | --- | --- |
| Hover/focus group insets | Unchanged in all 16 rest/first/deep/gap states | Five visible `8px` inter-group gaps in the expanded test tree; no within-group changes | Zero groups at rest; exactly one otherwise; deep and gap states activate only inner `How-to`, and every gap hit target is the nested `ul` with group 5 retained before/after the event |
| Group-ending horizontal dividers | Unchanged in all four states | The same five visible `8px` inter-group gaps; no within-group changes | `7/7` visible labeled groups have a computed `1px` divider in every light/dark and original/long-label state |

The regenerated standalone file also rendered the divider variant offline with DNS resolution disabled. Its overlay reported seven visible captions, unchanged heights, five inter-group gaps, and `7/7` visible group dividers; no missing-asset or JavaScript errors were reported.

## Regenerate

From this directory:

```sh
python3 build_prototype.py
python3 make_standalone.py
node capture.mjs iteration-7
```

`build_prototype.py` reads the existing target build at `docs/_build/installation/index.html`. `make_standalone.py` downloads the public Ubuntu fonts from `assets.ubuntu.com` once per URL and embeds them plus the local PNG assets; network access is needed only when regenerating the standalone file. `capture.mjs` uses installed `/snap/bin/chromium` through Node 22's built-in WebSocket support; it installs nothing and starts no persistent server. In the agent environment, Chromium must run outside the command sandbox because Snap cannot start inside it.

The regular `index.html` has the target's stylesheets inlined and its original scripts removed, but its web fonts remain external. `index-standalone.html` embeds those fonts and all image assets for offline use.
