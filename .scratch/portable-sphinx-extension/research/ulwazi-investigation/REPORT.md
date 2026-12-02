# Ulwazi Adjacent Captioned Toctree Divider Investigation

## Executive Summary

**Finding**: Ulwazi 1.0.3 does **not** provide any native visual divider between adjacent captioned toctree groups. The only visual separation is caption whitespace/typography (margin-top on captions). A prototype divider can be added with minimal CSS using the `submenu-caption-group-end` marker class.

---

## 1. Native Ulwazi Behavior (No Divider)

### DOM Structure
The built fixture shows adjacent captioned groups as flat siblings in a `<ul>`:

```html
<ul class="p-side-navigation__list">
  <li class="toctree-caption p-side-navigation__item">
    <p class="caption" role="heading"><span class="caption-text">Alpha</span></p>
  </li>
  <li class="toctree-l2 p-side-navigation__item">...</li>
  <li class="toctree-l2 p-side-navigation__item">...</li>
  <li class="toctree-l2 p-side-navigation__item submenu-caption-group-end">...</li>  <!-- Last item of Alpha group -->
  <li class="toctree-caption p-side-navigation__item">
    <p class="caption" role="heading"><span class="caption-text">Omega</span></p>
  </li>
  <li class="toctree-l2 p-side-navigation__item">...</li>
  <li class="toctree-l2 p-side-navigation__item submenu-caption-group-end">...</li>  <!-- Last item of Omega group -->
</ul>
```

### Existing Visual Separation
- **Caption typography**: `.p-side-navigation--raw-html .caption` has `margin: 0.5rem 0 0.25rem` (top/bottom margin)
- **No borders or pseudo-elements** on caption items or group-ending items
- **No `submenu-caption-group-end` marker** in the current implementation (added by prototype)

### Native `ul::after` Dividers
Vanilla CSS does provide `ul::after` dividers, but these are:
- Positioned at `bottom: -0.75rem` (below the entire list, not between groups)
- Styled with `background: var(--vf-color-border-low-contrast)`
- **Not suitable for group separation** - they appear after the whole `<ul>`, not between captioned groups

---

## 2. Relevant Ulwazi CSS Selectors and Variables

### Key Selectors
| Selector | Purpose |
|----------|---------|
| `.p-side-navigation--raw-html` | Root navigation container |
| `.p-side-navigation__list` | `<ul>` elements (position: relative) |
| `.p-side-navigation__item` | `<li>` elements (position: relative) |
| `.toctree-caption` | Caption `<li>` items (added by submenu_captions extension) |
| `.caption` | Caption `<p>` element |
| `.caption-text` | Caption text `<span>` |

### CSS Variables (Light/Dark)
| Variable | Light Mode | Dark Mode |
|----------|-----------|-----------|
| `--vf-color-border-low-contrast` | `rgba(0, 0, 0, 0.1)` | `rgba(255, 255, 255, 0.1)` |
| `--vf-color-border-default` | `rgba(0, 0, 0, 0.2)` | `rgba(255, 255, 255, 0.2)` |
| `--vf-color-text-default` | Dark text | Light text |

### Navigation Geometry
- `$nav-offset-left`: `1.1875rem` (19px = 3px indicator + 16px gap)
- `$nav-indent-step`: `1rem` (per-level indent)

---

## 3. Prototype Implementation

### Marker Class Addition
The prototype adds `submenu-caption-group-end` to the last `<li>` of each captioned group:

```python
# Post-processing approach (prototype)
for caption in captions:
    # Find next caption or end of list
    # Mark the item before it as group-end
    last_item = items[next_caption_idx - 1]
    last_item["class"].append("submenu-caption-group-end")
```

### Recommended CSS

```css
/*
  Group-ending divider for Ulwazi captioned toctree groups.
  Adapted from Canonical's custom.css lines ~171-196.
*/

/* Caption styling - ensure consistent spacing */
.p-side-navigation--raw-html .toctree-caption .caption {
    color: var(--vf-color-text-default);
    margin: 0;
}

/* Add top margin to captions that follow another group */
.p-side-navigation--raw-html li.toctree-caption:not(:first-child) {
    margin-top: 0.5rem;
}

/*
  Group-ending divider: 1px line after the last item of each captioned group.
  Note: .p-side-navigation__item already has position:relative in Vanilla,
  so we don't need to add it here.
*/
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

/* Dark mode: variable automatically adapts, no override needed */
/* --vf-color-border-low-contrast is rgba(255,255,255,0.1) in dark mode */
```

### Key Differences from Canonical CSS
| Canonical | Ulwazi Adaptation | Reason |
|-----------|-------------------|--------|
| `--color-background-border` | `--vf-color-border-low-contrast` | Vanilla variable |
| `--sidebar-item-spacing-horizontal` | `1.1875rem` | Ulwazi's `$nav-offset-left` |
| `--sidebar-item-spacing-vertical` | `0.5rem` | Matches existing caption margin |
| `left` and `right` inset | `left: 1.1875rem; right: 0` | Matches Ulwazi's existing `ul::after` style |

---

## 4. Positioning Assumptions

### Required Assumptions
1. **`.p-side-navigation__item` has `position: relative`** - Verified in Vanilla CSS. This is the containing block for the absolute-positioned pseudo-element.

2. **Divider inset**: `left: 1.1875rem` aligns with the text inset of navigation links (19px from left edge). This matches Ulwazi's existing `ul::after` divider style.

3. **`bottom: 0`**: Places the divider at the bottom edge of the last item in each group, immediately before the next caption.

4. **`z-index: 1`**: Ensures the divider appears above any background colors but below interactive elements.

### Potential Issues
- **Nested groups**: The divider uses `left: 1.1875rem` regardless of nesting level. For deeply nested groups, this may not align with the indented text. A more sophisticated approach would use `left: calc(1.1875rem + var(--nav-indent-step) * (depth - 1))` but this requires knowing the depth.
- **Long captions**: The divider is positioned relative to the last `<li>`, not the caption, so long captions don't affect divider positioning.

---

## 5. Browser Validation Checklist

The following items require browser validation (could not be completed in this environment):

- [ ] **Visual appearance**: Verify 1px divider is visible and correctly positioned
- [ ] **Light mode**: Check divider color (`rgba(0,0,0,0.1)`) is visible but subtle
- [ ] **Dark mode**: Check divider color (`rgba(255,255,255,0.1)`) is visible but subtle
- [ ] **Nested groups**: Verify divider alignment for level 2+ groups
- [ ] **Long captions**: Verify divider doesn't overlap with wrapped caption text
- [ ] **Hover states**: Ensure divider doesn't interfere with link hover backgrounds
- [ ] **Current page indicator**: Verify divider doesn't conflict with the 2px left border on `.current-page`
- [ ] **Responsive behavior**: Check divider on mobile drawer navigation

---

## 6. Commands Run

```bash
# Build original fixture
SUBMENU_CAPTIONS_THEME=ulwazi .venv/bin/sphinx-build -b html \
  tests/fixtures/positive .scratch/ulwazi-investigation/positive-ulwazi-html-enabled

# Build prototype with marker injection
cd .scratch/ulwazi-investigation
SUBMENU_CAPTIONS_THEME=ulwazi ../../.venv/bin/sphinx-build -b html . prototype-output

# Post-process to add markers
python3 add_markers.py prototype-output

# Inspect DOM structure
python3 -c "from bs4 import BeautifulSoup; ..."

# Extract CSS rules
python3 -c "import re; ..."
```

---

## 7. Artifacts

| File | Description |
|------|-------------|
| `.scratch/ulwazi-investigation/prototype-divider.css` | Recommended CSS for divider |
| `.scratch/ulwazi-investigation/add_markers.py` | Script to add `submenu-caption-group-end` markers |
| `.scratch/ulwazi-investigation/test-divider.html` | Standalone HTML test file |
| `.scratch/ulwazi-investigation/prototype-output/` | Built HTML with markers and CSS |

---

## 8. Recommendations for Wayfinder

1. **Add `submenu-caption-group-end` marker** to the `submenu_captions` extension (or a companion extension) to identify the last item of each captioned group.

2. **Use the prototype CSS** as a starting point, with the following considerations:
   - The `left: 1.1875rem` inset works for top-level groups but may need adjustment for nested groups
   - Consider using CSS custom properties for the inset to allow per-level customization

3. **Browser validation required** before production use, particularly for:
   - Nested group divider alignment
   - Dark mode contrast
   - Interaction with existing hover/current-page styles

4. **Deferred inset**: The Canonical CSS uses `left: var(--sidebar-item-spacing-horizontal); right: var(--sidebar-item-spacing-horizontal)` for a full-width inset divider. The prototype uses `right: 0` to match Ulwazi's existing `ul::after` style. The full inset approach could be adopted if preferred.
