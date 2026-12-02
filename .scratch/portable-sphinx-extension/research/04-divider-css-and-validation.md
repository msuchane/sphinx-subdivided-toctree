# What exact CSS and validation should the bundled divider treatment require?

Date: 2026-12-02  
Ticket: [`04-specify-divider-css-and-validation.md`](../issues/04-specify-divider-css-and-validation.md)

## Conclusion

The bundled CSS must ship two theme-scoped rule sets: the **Canonical/Furo production rules** already validated in `unified-ubuntu-documentation` and a **basic Ulwazi adaptation** derived from the prototype in ticket 02. Both reuse the `submenu-caption-group-end` marker on the last existing `<li>` of every nonempty captioned group and draw a `1px` pseudo-element divider. The hover/focus whole-group inset is excluded. `subdivided_toctree_css = False` must suppress all bundled CSS while leaving caption insertion, warnings, and structural classes untouched.

The Canonical/Furo rules are production-proven and can be packaged as-is. The Ulwazi rules are a justified starting point but need browser confirmation for nested-group alignment, long captions, current/hover interaction, and mobile drawer behavior before they can be called validated.

## 1. Canonical/Furo production CSS

The target project `unified-ubuntu-documentation` already carries the selected divider treatment in `docs/_static/css/custom.css` lines 171–196.[^target-css] These rules are the authoritative baseline for the portable extension.

### Packaged selectors and behavior

| Selector | Purpose |
|----------|---------|
| `.sidebar-tree .toctree-caption .caption` | Caption color and margin reset |
| `.sidebar-tree li.toctree-caption:not(:first-child)` | Inter-group top margin |
| `.sidebar-tree li.submenu-caption-group-end::after` | Group-ending divider pseudo-element |

### Exact rules to package

```css
/* Caption styling: softer color, no extra margin */
.sidebar-tree .toctree-caption .caption {
    color: color-mix(
        in srgb,
        var(--color-sidebar-caption-text) 85%,
        var(--color-sidebar-background)
    );
    margin: 0;
}

/* Add top margin to captions that follow another group */
.sidebar-tree li.toctree-caption:not(:first-child) {
    margin-top: var(--sidebar-item-spacing-vertical);
}

/* Group-ending divider: 1px line after the last item of each captioned group */
.sidebar-tree li.submenu-caption-group-end::after {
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

### Light/dark variables (Furo)

Furo defines the variables on `body` and switches them via `body[data-theme="dark"]` and `prefers-color-scheme: dark`.[^furo-css]

| Variable | Light mode | Dark mode |
|----------|-----------|-----------|
| `--color-background-border` | `#eeebee` | `#303335` |
| `--color-sidebar-caption-text` | `var(--color-foreground-muted)` = `#6b6f76` | `var(--color-foreground-muted)` = `#81868d` |
| `--color-sidebar-background` | `var(--color-background-secondary)` = `#f8f9fb` | `var(--color-background-secondary)` = `#1a1c1e` |
| `--sidebar-item-spacing-vertical` | `0.5rem` | `0.5rem` |
| `--sidebar-item-spacing-horizontal` | `1rem` | `1rem` |

No dark-mode override is needed in the bundled CSS because the variables adapt automatically.

### Group-end marker behavior

The target-local `submenu_captions.py` already adds `submenu-caption-group-end` to the last `<li>` of each captioned group during HTML post-processing.[^target-extension] The portable extension must preserve this behavior exactly:

- Mark the last existing item of every nonempty captioned group.
- Do not mark empty groups (no entries).
- Do not mark uncaptioned groups.
- Preserve existing classes (`toctree-l2`, `has-children`, `current`, etc.).

### Current-page indicator interaction

The target CSS also contains `.sidebar-tree li.current-page { border-left: 2px solid var(--color-brand-primary); }`.[^target-css] The divider's `z-index: 1` and `pointer-events: none` ensure it does not interfere with this indicator or with link hover backgrounds.

## 2. Basic Ulwazi CSS

Ulwazi 1.0.3 provides no native inter-group divider. Its native `ul::after` rule applies to the entire list, not individual caption groups.[^ulwazi-report] The prototype in ticket 02 supplies a minimal adaptation.

### Packaged selectors and behavior

| Selector | Purpose |
|----------|---------|
| `.p-side-navigation--raw-html .toctree-caption .caption` | Caption color and margin reset |
| `.p-side-navigation--raw-html li.toctree-caption:not(:first-child)` | Inter-group top margin |
| `.p-side-navigation--raw-html li.submenu-caption-group-end::after` | Group-ending divider pseudo-element |

### Exact rules to package

```css
/* Caption styling - match Ulwazi's existing caption styles */
.p-side-navigation--raw-html .toctree-caption .caption {
    color: var(--vf-color-text-default);
    margin: 0;
}

/* Add top margin to captions that follow another group */
.p-side-navigation--raw-html li.toctree-caption:not(:first-child) {
    margin-top: 0.5rem;
}

/* Group-ending divider: 1px line after the last item of each captioned group.
   Note: .p-side-navigation__item already has position:relative in Vanilla,
   so we don't need to add it here. */
.p-side-navigation--raw-html li.submenu-caption-group-end::after {
    background-color: var(--vf-color-border-low-contrast);
    bottom: 0;
    content: "";
    height: 1px;
    left: 1.1875rem; /* $nav-offset-left: 19px = 3px indicator + 16px gap */
    pointer-events: none;
    position: absolute;
    right: 0;
    z-index: 1;
}
```

### Light/dark variables (Vanilla/Ulwazi)

Vanilla defines variables on `:root` and `.is-light` / `.is-dark`.[^ulwazi-css]

| Variable | Light mode | Dark mode |
|----------|-----------|-----------|
| `--vf-color-border-low-contrast` | `rgba(0, 0, 0, 0.1)` | `rgba(255, 255, 255, 0.1)` |
| `--vf-color-text-default` | `#000` | `hsl(0, 0%, 100%)` |

No dark-mode override is needed because the variable adapts automatically. The prototype's `body.is-dark` rule is redundant and can be dropped.

### Differences from Canonical/Furo and their justification

| Canonical/Furo | Ulwazi adaptation | Justification |
|----------------|-------------------|---------------|
| `--color-background-border` | `--vf-color-border-low-contrast` | Vanilla variable for subtle borders |
| `--sidebar-item-spacing-horizontal` | `1.1875rem` | Ulwazi's `$nav-offset-left` (19px = 3px indicator + 16px gap) |
| `--sidebar-item-spacing-vertical` | `0.5rem` | Matches existing caption margin in Ulwazi |
| `left` and `right` both inset | `left: 1.1875rem; right: 0` | Matches Ulwazi's existing `ul::after` style |
| `color-mix(...)` caption color | `var(--vf-color-text-default)` | Ulwazi captions already use this color; no need for a custom mix |

### Rules needing adjustment or browser confirmation

1. **Nested-group alignment**: The fixed `left: 1.1875rem` works for top-level groups but may not align with indented text at deeper nesting levels. Browser confirmation is needed; if misaligned, consider `left: calc(1.1875rem + var(--nav-indent-step) * (depth - 1))` or per-level custom properties.
2. **Long captions**: The divider is positioned relative to the last `<li>`, not the caption, so long captions should not affect positioning. Confirm in browser.
3. **Current-page indicator**: Ulwazi uses `a[aria-current="page"]::before` for the current-page left border. Verify the divider does not conflict.
4. **Mobile drawer**: Verify divider visibility and alignment in the mobile navigation drawer.

## 3. `subdivided_toctree_css = False` behavior

Per the map, `subdivided_toctree_css` is a Boolean `conf.py` value defaulting to `True`. It controls **all bundled CSS**, not caption insertion, warnings, or structural classes.[^map]

When `False`:
- The extension must not inject or link any bundled CSS.
- Caption `<li>` elements and `submenu-caption-group-end` markers must still be inserted.
- Warnings for ambiguous/mismatched navigation must still fire.
- The target project can supply its own CSS if desired.

## 4. Fixture assertions

The existing test suite in `tests/test_submenu_captions.py` already asserts caption insertion and group structure. The following assertions should be added or confirmed for the divider treatment:

### Canonical/Furo fixture

- [ ] Every nonempty captioned group's last `<li>` has `submenu-caption-group-end` in its class list.
- [ ] Empty captioned groups have no `submenu-caption-group-end` marker.
- [ ] Uncaptioned groups have no `submenu-caption-group-end` marker.
- [ ] The marker preserves existing classes (`toctree-l2`, `has-children`, `current`, `current-page`).
- [ ] Caption `<li>` elements have no `<a>`, `<ul>`, `<input>`, or `<label>` children.
- [ ] Caption `<li>` elements have no `current`, `current-page`, or `has-children` classes.
- [ ] The number of `submenu-caption-group-end` markers equals the number of nonempty captioned groups.

### Ulwazi fixture

- [ ] Same marker assertions as Canonical/Furo.
- [ ] Caption `<li>` elements use `p-side-navigation__item` class.
- [ ] The sidebar selector is `nav.p-side-navigation--raw-html`.
- [ ] Help panel (`.p-help-links`) remains outside the captioned `<ul>`.

## 5. Desktop/mobile browser checks

The earlier prototype report explicitly leaves browser checks outstanding.[^ulwazi-report] The following checks must be completed before the Ulwazi treatment is considered validated. Canonical/Furo checks are confirmatory because the treatment is already in production use.

### Adjacent groups

- [ ] **Desktop light**: Verify a visible `1px` divider between adjacent captioned groups.
- [ ] **Desktop dark**: Verify divider color adapts (`rgba(255,255,255,0.1)` in Ulwazi, `#303335` in Furo).
- [ ] **Mobile light/dark**: Verify divider visibility in the mobile drawer.

### Nested groups

- [ ] **Desktop**: Verify divider alignment for level 2+ groups; confirm `left` inset matches text indentation.
- [ ] **Mobile**: Verify nested dividers in the mobile drawer.

### Long captions

- [ ] **Desktop**: Verify divider does not overlap wrapped caption text.
- [ ] **Mobile**: Verify long captions and dividers in the mobile drawer.

### Current/hover states

- [ ] **Current page**: Verify divider does not conflict with the current-page left border (`2px` in Furo, `0.1875rem` in Ulwazi).
- [ ] **Hover**: Verify divider does not interfere with link hover backgrounds.
- [ ] **Focus**: Verify divider does not interfere with focus outlines.

### Light/dark mode

- [ ] **Furo**: Toggle `body[data-theme="dark"]` and verify divider color.
- [ ] **Ulwazi**: Toggle `.is-dark` and verify divider color.

## 6. What the earlier prototype did and did not validate

The Ulwazi investigation built the fixture, injected markers, and inspected the DOM. It did **not** run browser checks; its report lists them as outstanding.[^ulwazi-report] The Canonical/Furo divider treatment was validated in the earlier `nested-sidebar-caption-styling` prototype (revision 7) with Chromium 157 captures across 20 states, including light/dark and original/long labels.[^prototype-readme] That validation covers the Canonical/Furo stack only; it does not substitute for Ulwazi browser checks.

## Sources

[^target-css]: `unified-ubuntu-documentation/docs/_static/css/custom.css`, lines 171–196. Inspected 2026-12-02.
[^target-extension]: `unified-ubuntu-documentation/docs/_ext/submenu_captions.py`, group-end marker insertion. Inspected 2026-12-02.
[^furo-css]: `furo/theme/furo/static/styles/furo.css`, CSS custom properties and dark-mode rules. Inspected 2026-12-02.
[^ulwazi-css]: `ulwazi/theme/ulwazi/static/css/vanilla-main.css` and `sidenav.css`, Vanilla variables and side-navigation rules. Inspected 2026-12-02.
[^ulwazi-report]: `.scratch/portable-sphinx-extension/research/ulwazi-investigation/REPORT.md`, sections 1–5. The report explicitly states browser checks are outstanding.
[^prototype-readme]: `.scratch/nested-sidebar-caption-styling/prototype/README.md`, revision 7 measured results.
[^map]: `.scratch/portable-sphinx-extension/map.md`, Notes section.
