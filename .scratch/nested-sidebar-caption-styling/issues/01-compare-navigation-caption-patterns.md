# Which comparable projects offer useful in-navigation caption patterns?

Type: research
Status: resolved
Blocked by:

## Question

Research how established documentation themes and design systems visually distinguish static section captions or group labels within left-hand navigation. Include the target's actual Canonical/Furo baseline and a focused set of comparable projects such as Sphinx RTD Theme, PyData Sphinx Theme, Sphinx Book Theme, MkDocs Material, and Canonical/Vanilla where applicable. Use primary sources and record concrete typography, color, capitalization, indentation/alignment, marker, and spacing treatments with URLs. Distinguish static labels from collapsible category links. Assess which ideas can make the target's nested `.toctree-caption` items more distinct without changing their existing vertical item spacing or markup, and identify options worth prototyping. Save the evidence in `research/01-comparable-navigation-caption-patterns.md` and resolve this ticket with a concise summary.

## Answer

Completed the [comparable navigation caption research](../research/01-comparable-navigation-caption-patterns.md). Vanilla's text-only headings and PyData's normal-case, primary-text captions are the strongest patterns; RTD supports an optional accented small-caps direction, while Material clarifies the difference between static section labels and collapsible category links. Prototype (1) normal-case primary-text captions, (2) a layout-neutral inset left rule, or (3) accented small caps, all scoped to `.sidebar-tree .toctree-caption` and preserving the existing margin, padding, font size, line height, markup, and navigation behavior. All cited sources were verified at pinned upstream revisions; comparison themes were not locally rendered.
