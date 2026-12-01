# Which nested-caption style should the target adopt?

Type: grilling
Status: open
Blocked by: 02, 04

## Question

With the group-ending horizontal divider now selected, settle the remaining implementation-ready details: typography, color, capitalization, alignment/indentation, divider placement, and inter-group gaps while preserving within-group item spacing and the existing list structure. Confirm behavior for light/dark themes, deeper nesting, long captions, and current-page links. Record the selected narrowly scoped CSS, the required group-end class annotation on existing `<li>` elements, and validation requirements precisely enough for a later implementation step. The hover/focus whole-group inset and its event handling are deferred and out of scope.

## Comments

### 2026-12-01 — User selected revision 6

The user explicitly chose the revision-6 hover/focus-only whole-group inset documented in [Which nested-caption treatments work in the real target navigation?](02-prototype-nested-caption-treatments.md). The centered side-rule option is not selected. With ticket 02 resolved, use the chosen behavior and its prototype evidence as fixed input to the remaining implementation-ready CSS/event-handling specification; no further aesthetic alternatives are under consideration.

### 2026-12-01 — Divider alternative requested for comparison

After selecting revision 6, the user requested one additional comparison: no insets, with every labeled toctree ending in a horizontal divider based on the theme's existing line style. [How does a divider-terminated labeled toctree compare with the selected inset?](04-prototype-group-ending-dividers.md) tracks that prototype. The final selection remains open pending human comparison.

### 2026-12-01 — User changed selection to dividers

The user selected the simpler group-ending horizontal divider and explicitly deferred the more complex hover/focus inset for later consideration, outside the current scope. [How does a divider-terminated labeled toctree compare with the selected inset?](04-prototype-group-ending-dividers.md) records the decision. Use the divider as fixed input to this ticket's remaining CSS, helper-annotation, and validation specification; no further aesthetic alternatives or inset event-handling design are in scope.
