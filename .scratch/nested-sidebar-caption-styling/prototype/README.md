# Throwaway nested-caption prototypes

Prototypes of the real `unified-ubuntu-documentation` installation navigation, switchable via `?variant=` on a generated copy of the rendered page. The target repository is not modified.

## Latest: revision 6

Open **`index.html`** in a browser. The floating bar supports previous/next arrows (including keyboard left/right), light/dark mode, and original/long labels.

For offline sharing, use **`index-standalone.html`** (about 1.6 MB). It embeds all images, the favicon, and all eight Ubuntu WOFF2 fonts as data URIs; no server, sibling assets, or network access are needed. `standalone-offline.png` is a validation capture made with DNS resolution disabled.

Two variants remain:

- `index.html?variant=group-gap-hover` — whole-group inset with `0.5rem` inter-group gaps, shown only while the group is hovered or keyboard-focused
- `index.html?variant=center-lines` — centered captions with horizontal rules filling the sides

For deterministic hovered previews, use `index.html?variant=group-gap-hover&hover=1` for the first group or `index.html?variant=group-gap-hover&hover=deep` for a deeply nested item. Open **`comparison-iteration-6.html`** for resting, first-group-hover, deep-hover, and inter-group-gap captures in light/dark mode with original/long labels. Full-page light-mode captures are in `screenshots-iteration-6/full-*.png`.

Revision 6 makes inter-group gaps **neutral**: they preserve the current inner inset and never activate an ancestor folder's inset. It retains the innermost-only behavior, painting above link hover backgrounds, and softer caption/rule contrast. Earlier artifacts remain available:

- Revision 1: `comparison-iteration-1.html`, `measurements.json`, `screenshots/`
- Revision 2: `comparison-iteration-2.html`, `measurements-iteration-2.json`, `screenshots-iteration-2/`
- Revision 3: `comparison-iteration-3.html`, `measurements-iteration-3.json`, `screenshots-iteration-3/`
- Revision 4: `comparison-iteration-4.html`, `measurements-iteration-4.json`, `screenshots-iteration-4/`
- Revision 5: `comparison-iteration-5.html`, `measurements-iteration-5.json`, `screenshots-iteration-5/`

### Whole-group implementation caveat

The current navigation is a flat list: a caption `<li>` is followed by its link `<li>` elements, then the next caption. CSS cannot reliably select “all siblings until the next caption,” nor can it apply group-wide hover without a group container. The prototype therefore:

1. Adds `prototype-caption-group` and a unique `data-prototype-group` value to each **existing** `<li>`.
2. Uses delegated `mouseover`/`mouseleave` and `focusin`/`focusout` handlers on the sidebar to select the closest annotated group, clear every other group, and toggle `prototype-group-hover` only on members of that innermost group. A `mouseover` whose hit target is a `<ul>` is treated as a neutral list gap and leaves the current group unchanged.

It does not wrap, split, or restructure any lists. If this variant is selected, the target-local helper would need equivalent class annotations and the target would need a small event handler. The centered side-rule treatment needs neither group classes nor JavaScript.

### Candidate CSS

```css
/* Shared softer colors */
.sidebar-tree {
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
.sidebar-tree .toctree-caption .caption {
    color: var(--prototype-caption-color);
}

/* 1. Hover/focus-only whole-group inset with inter-group gaps */
.sidebar-tree li.prototype-caption-group.prototype-group-hover::after {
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
.sidebar-tree li.toctree-caption.prototype-caption-group:not(:first-child) {
    margin-top: var(--sidebar-item-spacing-vertical);
}

/* 2. Centered caption with side rules */
.sidebar-tree .toctree-caption .caption {
    position: relative;
    text-align: center;
}
.sidebar-tree .toctree-caption .caption::before {
    background: var(--prototype-rule-color);
    content: "";
    height: 1px;
    left: var(--sidebar-item-spacing-horizontal);
    position: absolute;
    right: var(--sidebar-item-spacing-horizontal);
    top: calc(var(--sidebar-item-spacing-vertical) + 0.5em);
}
.sidebar-tree .toctree-caption .caption-text {
    -webkit-box-decoration-break: clone;
    background: var(--color-sidebar-background);
    box-decoration-break: clone;
    margin: 0 -0.5rem;
    padding: 0 0.5rem;
    position: relative;
}
```

The hover rule is an absolutely positioned pseudo-element with `pointer-events: none`; it does not affect layout and paints above link hover backgrounds. The centered side rule is painted behind the text and masked by the text background. Negative margins cancel the text padding's effect on wrapping. For a multi-line caption, the side rule appears only beside the first text row.

Both candidates retain the target's existing caption `margin: 0`, padding, font size, line height, list structure, and collapse behavior. The hover variant deliberately retains spacing **between** groups, never between a group's ordinary links.

## Measured results

Chromium 157 captured 20 revision-6 states: the hover variant in light/dark mode with original/long labels at rest, with the first group hovered, with a deeply nested Disk encryption link hovered, and after moving from that link into the How-to/Reference gap, plus the centered variant in light/dark mode with original/long labels. First/deep hovers force the corresponding link's real `:hover` state. Gap captures record the hit-tested element and active groups immediately before and after the gap event. See `measurements-iteration-6.json` for dimensions and interaction state.

| Variant | Caption and item heights | Additional spacing | Interaction check |
| --- | --- | --- | --- |
| Hover/focus group insets | Unchanged in all 16 rest/first/deep/gap states | Five visible `8px` inter-group gaps in the expanded test tree; no within-group changes | Zero groups at rest; exactly one otherwise; deep and gap states activate only inner `How-to`, and every gap hit target is the nested `ul` with group 5 retained before/after the event |
| Centered with side rules | Unchanged in all four states | None | Not applicable |

## Regenerate

From this directory:

```sh
python3 build_prototype.py
python3 make_standalone.py
node capture.mjs iteration-6
```

`build_prototype.py` reads the existing target build at `docs/_build/installation/index.html`. `make_standalone.py` downloads the public Ubuntu fonts from `assets.ubuntu.com` once per URL and embeds them plus the local PNG assets; network access is needed only when regenerating the standalone file. `capture.mjs` uses installed `/snap/bin/chromium` through Node 22's built-in WebSocket support; it installs nothing and starts no persistent server. In the agent environment, Chromium must run outside the command sandbox because Snap cannot start inside it.

The regular `index.html` has the target's stylesheets inlined and its original scripts removed, but its web fonts remain external. `index-standalone.html` embeds those fonts and all image assets for offline use.
