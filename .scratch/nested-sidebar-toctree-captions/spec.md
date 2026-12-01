# Nested sidebar toctree captions

Date: 2026-11-26
Status: Implementation-ready specification; no production implementation included
Target: `unified-ubuntu-documentation`, branch `submenu-captions`

## Goal

Show native, non-root toctree captions as static labels inside their corresponding folders in the left global navigation. Use the least invasive target-local customization, preserve native page-body and PDF behavior, and keep the implementation reusable across Canonical/Furo and Ulwazi without creating a package yet.

## Decided behavior

1. **Native captions are the only label source.** Read `:caption:` from non-root `toctree` directives. Ordinary MyST headings have no influence on sidebar captions.
2. **Captions are static navigation content.** Inject every eligible caption into its owning navigation submenu on every HTML page where that submenu is present. Do not select captions using the current page or its ancestors.
3. **Expansion controls visibility.** A caption is visible whenever its containing submenu is open, including when the submenu was opened manually or because a descendant submenu or page is current. A collapsed submenu hides its captions together with its links.
4. **All open levels retain their captions.** A descendant's activity never removes or replaces captions belonging to an ancestor submenu.
5. **Existing entries remain authoritative.** Preserve every navigation link, its order, current-page state, expander controls, and builder-generated URL. Add no duplicate links or secondary local navigation trees.
6. **Root and uncaptioned toctrees remain unchanged.** Existing root captions retain their native behavior. Uncaptioned groups receive no generated label.
7. **Page bodies remain native.** Do not suppress or remove native body captions in the initial implementation. Existing headings and body toctree output remain unchanged.
8. **The integration is HTML-only.** LaTeX/PDF document inclusion, headings, body output, and contents metadata must not change.

## Non-goals

- Adding captions to the right-hand “On this page” sidebar.
- Suppressing native captions in the HTML page body.
- Displaying every nested caption expanded at once regardless of submenu collapse state.
- Migrating documentation beyond the representative `docs/installation/index.md` change.
- Migrating the target project to Ulwazi.
- Supporting arbitrary Sphinx themes or every toctree-transforming extension.
- Creating a standalone package, changing upstream Sphinx/Furo/Ulwazi, or implementing the solution as part of this planning effort.

## Approach selection

| Candidate | Decision | Reason |
| --- | --- | --- |
| Native Sphinx syntax/configuration alone | Reject | Sphinx drops nested captions while recursively resolving the root global toctree. |
| Configure or compose `sphinx-structured-toc` and `sphinx-filtered-toctree` | Reject | Structured TOC creates independent body lists; filtered TOC only removes entries. Neither restores nested global-sidebar captions. |
| Target theme template override plus helper | Superseded | Furo and Ulwazi have different template names and transformed navigation contracts. |
| Standalone extension now | Defer | Packaging and compatibility costs are unnecessary before the target behavior is proven. Keep the target-local module generic for later extraction. |
| Upstream Sphinx or theme change | Reject for this effort | A target-local HTML integration is sufficient and avoids an upstream dependency. |
| Early target-local `toctree()` context wrapper | **Select** | Both Furo and Ulwazi consume Sphinx's pre-theme navigation HTML, so one HTML-only seam can serve both without template overrides. |

## Target integration

Add a small target-owned extension module at `docs/_ext/submenu_captions.py` and register it from `docs/conf.py`. Add the conventional `_ext` import-path setup if it is not already present. The module must contain no target document names or caption text.

Do not override `sidebar/navigation.html`, `globaltoc.html`, or any other theme template.

### Event and callable contract

The extension's `setup(app)` connects an `html-page-context` handler at priority **400**, before Furo's and Ulwazi's default-priority handlers.

For each page, the handler wraps `context["toctree"]` while preserving the original callable and all positional/keyword arguments. The wrapper:

1. Delegates unchanged unless `titles_only is True`. This excludes Ulwazi's separate breadcrumb-related call, which uses `titles_only=False`.
2. Calls the original callable exactly once for a navigation-shaped call and parses its returned HTML fragment.
3. Adds captions to eligible nested submenus in that fragment.
4. Returns the modified fragment so the active theme performs its normal navigation transformation afterward.

Do not modify `context["body"]`, rendered theme-specific navigation variables, or LaTeX state.

### Source projection

Read raw toctree nodes from `env.tocs[docname]`, not from the resolved global tree, which has already lost nested captions. For every non-root document with at least one nonempty captioned toctree, build an ordered projection:

```text
SourceGroup(
    ordinal,                  # toctree position within the source document
    caption: str | None,
    hidden: bool,
    entries: [EntryKey, ...],
)
EntryKey = internal docname | external URL
```

Retain uncaptioned groups for positional alignment. Preserve source order. Internal entries use their normalized docnames even when custom link text is present. External entries use their literal URLs.

Exclude `root_doc`. If `includehidden=False`, omit hidden groups from the projection; both supported themes currently request `includehidden=True`.

### Submenu lookup

For each source document with captions:

1. Compute its expected direct-link URL with `builder.get_relative_uri(pagename, docname)`.
2. Find navigation `<li>` elements whose **direct** internal `<a>` has that `href`. Do not match link text and do not require a `current` class: captions are static on unrelated pages too.
3. If there is no matching item, skip the document; its submenu is not represented in this rendered tree.
4. If there is more than one matching item, leave all occurrences unchanged and emit an actionable warning identifying the document and ambiguous inclusion.
5. Otherwise, use the matching item's direct child `<ul>`. Nested descendant lists do not participate in this document's alignment.

### Entry alignment and fail-closed behavior

Flatten the source groups into `(group_ordinal, EntryKey)` pairs. Compare them positionally with the submenu's original direct `<li>` children:

- For an internal entry, compare its docname-derived relative URI with the item's direct `<a href>`.
- For an external entry, compare the literal URL with the direct `<a href>`.
- Ignore descendant `<li>` elements and their links.
- Require equal lengths and equality at every position, including uncaptioned groups.

If the submenu is missing, has no direct list despite nonempty source entries, or alignment fails, leave that submenu unchanged and emit an actionable warning with the document name and mismatch reason. Do not guess caption boundaries, partially insert a group's captions, or duplicate entries. Warning-as-error builds therefore expose unsupported conditional filtering or generated-entry structures instead of silently producing incorrect navigation.

Ordinary duplicate leaf entries remain supported because matching is positional. Multiply included index documents are ambiguous and follow the warning path above.

### Caption insertion

Before the first existing item of each nonempty captioned group, insert exactly one caption-only list item into the existing submenu `<ul>`:

```html
<li class="toctree-caption">
  <p class="caption" role="heading">
    <span class="caption-text">Native caption</span>
  </p>
</li>
```

Insert captions for every captioned group in the submenu, not only the group containing the current page. Uncaptioned groups receive no item. Use `(docname, toctree ordinal)` as the logical caption identity; never deduplicate by caption text.

Do not split the submenu into multiple `<ul>` elements. A single list with caption-only items preserves Furo and Ulwazi collapse behavior; split sibling lists can leave captions visible or entries incorrectly hidden.

The inserted item contains no anchor or nested list, so neither theme should create an expander for it. Ulwazi may add its normal list-item classes. Existing root captions are outside this transformation and remain untouched.

## Representative target migration

On target branch `submenu-captions`, change only `docs/installation/index.md`. Add the following native options to its five existing toctrees, leaving all headings, entries, and `:titlesonly:` options unchanged:

```diff
 :::{toctree}
+:caption: Installation basics
 :titlesonly:
```

```diff
 ## Disk encryption
 :::{toctree}
+:caption: Disk encryption
 :titlesonly:
```

```diff
 ## Dual boot
 :::{toctree}
+:caption: Dual boot
 :titlesonly:
```

```diff
 ## Autoinstallation
 :::{toctree}
+:caption: Autoinstallation
 :titlesonly:
```

```diff
 ## Advanced installation and options
 :::{toctree}
+:caption: Advanced installation and options
 :titlesonly:
```

The resulting installation submenu groups its existing entries under those five static captions. Native captions may also appear in the installation page body alongside existing headings; that duplication is accepted for the initial implementation and must not be suppressed by this work.

Validation pages include:

- `docs/installation/index.md` and direct leaf `create-a-bootable-usb-stick.md`.
- `docs/installation/disk-encryption/index.md` and a descendant leaf.
- `docs/installation/dual-boot/index.md` and a descendant leaf, proving that ordinary descendant headings do not become captions.
- `docs/installation/advanced-installation/index.md` and a descendant leaf, covering hidden nested toctrees and explicit entry titles.
- An unrelated current page, proving that manually expanding the installation folder still reveals its five static captions and that no links or current-page states are corrupted.

## Theme compatibility and styling

The caption extraction, source projection, submenu lookup, alignment, and insertion logic are shared across themes. There are no theme template adapters.

Reuse Sphinx's native caption markup and each theme's existing caption styles:

- Canonical/Furo: `.sidebar-tree .caption` supplies the existing caption typography. Canonical's direct-child home-page separator rules do not automatically apply to nested captions.
- Ulwazi: `.p-side-navigation--raw-html .caption` supplies its native caption typography. Nested indentation may differ from link indentation.

Do not add CSS preemptively. If browser validation reveals a concrete spacing, indentation, wrapping, or separator problem, keep any corrective CSS narrowly scoped to `.toctree-caption` within the relevant theme's navigation container. Do not force Canonical's top-level separator borders into nested lists.

The target's nested captions must have the same vertical spacing as adjacent navigation items, without the default caption style's extra whitespace above and below. For Canonical/Furo, retain the standard navigation-item padding and remove only the additional caption margin:

```css
.sidebar-tree .toctree-caption .caption {
    margin: 0;
}
```

This override is limited to inserted nested captions; existing root captions remain untouched.

### Ulwazi check

Test the shared helper against **Ulwazi 1.0.3** in a small independent Sphinx fixture, not by migrating the target project. The fixture enables only the components needed for MyST, the helper, and the selected theme. Installing Ulwazi and running this fixture is the intended lightweight compatibility check.

If Ulwazi cannot be tested without a lengthy project theme migration or environment reconstruction, skip that check with an explicit warning in the implementation report. Do not claim Ulwazi validation passed; leave its browser and build checks as manual follow-up work.

## Test matrix

### Shared fixture

Use a compact MyST fixture containing:

- Root captions as an unchanged control.
- A nested index with two consecutive captioned toctrees and distinct entries.
- Mixed captioned and uncaptioned toctrees.
- A child index with its own captions and a deep descendant leaf.
- A sibling branch with different captions.
- Direct leaves, custom entry titles, an external entry, hidden entries, and `:titlesonly:`.
- An empty toctree and a duplicate leaf entry.

Keep intentional warning cases out of this positive fixture so its warning-as-error builds can succeed. Use separate negative fixtures for a conditionally filtered or otherwise mismatched toctree and for a multiply included captioned index.

Run fixture builds with warnings treated as errors against:

| Theme stack | `html` | `dirhtml` | Browser |
| --- | --- | --- | --- |
| Sphinx 7.4.7, `canonical_sphinx` 0.7.1, Furo 2025.12.19 | Required | Required | Required when tooling is available |
| Sphinx 7.4.7, Ulwazi 1.0.3, `sphinx-basic-ng` 1.0.0b2 | Required when lightweight setup works | Required when lightweight setup works | Required when tooling is available |

For the root page, nested index, deep leaf, and unrelated sibling page, assert:

1. Every eligible nested caption occurs exactly once in its owning submenu on **every page**, regardless of the current page.
2. Caption order matches source toctree order, including groups before and after uncaptioned groups.
3. Root captions remain exactly once and unchanged.
4. No navigation link is added, removed, moved, or duplicated.
5. Existing current-page classes, `aria-current`, and expander controls remain correct for each page.
6. Article-body headings, toctrees, and native captions remain unchanged.
7. `dirhtml` URLs remain correct from deeply nested pages.
8. Caption-only items have no expander or current-page link semantics.
9. Empty captioned groups produce no empty caption item.

Run the negative fixtures independently from the positive warning-as-error builds. Assert that the mismatched toctree leaves its submenu unchanged and emits the specified alignment warning. For the multiply included captioned index, assert that every occurrence remains unchanged and that the document-specific ambiguity warning is emitted. These are expected-warning tests, not passing warning-free builds.

For Ulwazi, additionally assert that breadcrumb generation is unchanged and that any enabled help-link panel remains outside the transformed toctree navigation.

### Target builds

Run both target HTML builders with warnings treated as errors:

- The normal `make html` target for dirhtml.
- An equivalent explicit `sphinx-build -b html` invocation for the HTML builder.

Run full LaTeX/PDF generation with `--fail-on-warning`; the target's existing `make pdf` does not itself supply that flag. Verify that existing headings, body captions, document inclusion, contents metadata, and final PDF output remain valid.

### Browser checks

Using dirhtml output, check desktop and narrow/mobile layouts for both theme stacks when available:

- Collapsed folders hide both captions and links.
- Manually opening any folder reveals its static captions, including folders unrelated to the current page.
- Opening a nested child folder does not remove ancestor captions.
- Current pages and descendant folders expand correctly.
- Collapse/expand controls, mobile drawer behavior, wrapping, overflow, indentation, spacing, and separators remain usable.
- Root captions provide the unchanged visual control.

If browser, PDF, Ulwazi, or other tooling is unavailable, proceed with an explicit warning listing the unrun checks and provide this manual checklist. Never report an unrun check as passing.

## Maintenance and future extraction

- Support the target's current stack initially; do not claim a broad Sphinx/theme compatibility matrix.
- Re-run the fixture matrix on Sphinx, Canonical/Furo, or Ulwazi upgrades. Furo labels sidebar customization unstable, and Ulwazi's corresponding internal seams have no verified stability commitment.
- Keep the helper independent of target docnames and caption wording so it can later become a standalone extension without redesigning its core algorithm.
- Treat conditional toctrees and extensions that alter resolved entries as unsupported unless strict alignment succeeds and dedicated fixtures prove the behavior.

## Implementation sequence

1. Add the target-local extension module and register its priority-400 HTML handler.
2. Add the shared fixture and DOM tests for Canonical/Furo; add Ulwazi through the lightweight fixture if available.
3. Apply the five-caption change to `docs/installation/index.md`.
4. Run the target HTML, dirhtml, PDF, and browser validation gates.
5. Add narrowly scoped CSS only if visual checks identify a concrete defect.
6. Report any skipped tooling checks as warnings with manual follow-up instructions.

## Evidence

- [Native sidebar caption behavior](research/01-native-sidebar-caption-behavior.md)
- [Existing toctree extension capabilities](research/02-existing-toctree-extensions.md)
- [Ulwazi navigation source, version 1.0.3](https://github.com/canonical/ulwazi/tree/aba05e9eaa043063275a4a1c860d75260119577c)
- [Furo sidebar customization](https://pradyunsg.me/furo/customisation/sidebar/)

No design questions remain. Browser appearance and unavailable-tool checks are validation follow-ups, not unresolved product decisions.
