# Can existing toctree extensions provide nested sidebar captions?

Date: 2026-11-26  
Ticket: [`02-existing-toctree-extensions.md`](../issues/02-existing-toctree-extensions.md)

## Conclusion

**No—not with the required contextual behavior in the Canonical/Furo left global sidebar.**

- `sphinx-structured-toc` deliberately creates thematic link lists in the **page body**, independently of Sphinx's toctree system. Its `domain` and `slice` labels are not toctree captions and never enter the resolved global navigation tree.[^structured-docs][^structured-source]
- `sphinx-filtered-toctree` is a real `TocTree` subclass and inherits `:caption:`, but it only removes tagged entries before delegating to Sphinx. It adds no grouping, caption propagation, or active-branch behavior.[^filtered-source]
- Sphinx itself drops captions from child-document toctrees when it resolves the root document's global toctree. Consequently, changing a nested `toctree` to `filtered-toctree` does not change where its caption appears.[^sphinx-resolver]
- Configuring or composing these extensions can provide grouped **body** links plus an ordinary document hierarchy, but not contextual nested **sidebar** captions. A custom sidebar template or other HTML integration would be new project/theme work, not an existing-extension configuration; this finding does not imply that an upstream PR is required.

## Evidence and versions

The target was inspected read-only at commit `d3d7f9e83514173c10497a601b44be9ea350d883` (`2026-11-25T18:55:13+01:00`). Its `docs/.venv` contains:

| Component | Installed version |
| --- | --- |
| Sphinx | 7.4.7 |
| `sphinx-structured-toc` | 0.2.1 |
| `sphinx-filtered-toctree` | 0.1.0 |
| `canonical-sphinx` | 0.7.1 |
| Furo | 2025.12.19 |
| MyST Parser | 4.0.1 |

The installed package source and `dist-info/METADATA` were checked directly. Both extensions declare `sphinx~=7.0` and Python `>=3.10`; the latest PyPI metadata matches those constraints and the two installed extension versions.[^package-metadata]

## Target project and the disabled experiment

Both extensions are dependencies and enabled extensions in the target: `docs/requirements.txt:16,47` and `docs/conf.py:329,349`. There is no target `toc_filter_exclude` setting and no active `filtered-toctree` use. The target also has no `html_sidebars` or navigation-template override.[^target-config]

The disabled structured-toc experiment is a commented block in the **home page body**, under “In this documentation” (`docs/index.md:111-140`). It groups installation links into `Basic installation`, `Disk encryption`, and `Dual-booting` slices. The only recorded explanation is “It isn't quite working yet”; the history does not identify a more specific failure:

1. `74d4f4f0` installed the extension.
2. `ea60c83b` converted the installation domain's manual body links to `domain`/`slice`.
3. `09db1b04` reverted that conversion.
4. `05e7684b` restored the example only as a comment.[^experiment-history]

This was therefore not evidence of a nested-sidebar implementation attempt. It was a page-body authoring experiment. Current nested index pages instead use ordinary MyST headings followed by consecutive, generally uncaptioned `toctree` blocks—for example `docs/how-to/installation/index.md` and `docs/how-to/system-management/index.md`.[^target-config]

## Actual capabilities and MyST authoring

### `sphinx-structured-toc`: accessible thematic body lists

The official documentation is explicit: “this is _independent_ of Sphinx's `toctree`s”; the extension displays a thematic table of contents rather than building the site's page tree.[^structured-docs]

A `domain` contains one or more named `slice` blocks. Each slice item must be exactly one `{doc}` role, optionally followed by `slice` and/or `domain` to add context to the accessible link name. A domain without an explicit name derives one from its enclosing section heading. MyST directives and roles use the standard brace/fence syntax; nested directives need a longer outer fence.[^myst][^structured-usage]

```markdown
:::{domain}
::::{slice} Basic installation
{doc}`installation/create-a-bootable-usb-stick`
{doc}`installation/install-ubuntu-desktop`
::::
::::{slice} Disk encryption
{doc}`installation/disk-encryption/encrypt-your-disk-with-tpm`
{doc}`Reference <installation/disk-encryption/index>` slice
::::
:::
```

The implementation registers custom `Domain`, `Slice`, and `SliceItem` nodes, not a `TocTree` directive. Its HTML visitors emit a `<nav class="domain-list">` with nested lists and ARIA labelling. It also adds `domain-list.css` to every page and installs a global HTML reference-visitor override for marked slice items.[^structured-source]

Consequences:

- Slice labels are **not** Sphinx `p.caption`/`span.caption-text` nodes.
- The links do not establish toctree parent/child relationships, next/previous order, or sidebar entries. The documents still need real toctree inclusion (or explicit orphan/exclusion handling).[^sphinx-toctree-docs]
- Using it alongside real toctrees for the same grouping duplicates the link list and its maintenance in two authoring structures.
- LaTeX has dedicated visitors that emit bold slice labels and `itemize` lists. The official reference notes that PDF gets links without the additional ARIA context; there is no sidebar equivalent.[^structured-latex]

### `sphinx-filtered-toctree`: native toctrees minus tagged entries

MyST can use native options, including `:caption:`, because the directive subclasses Sphinx's `TocTree` and calls `super().run()` after filtering.[^filtered-source][^sphinx-toctree-docs]

```markdown
:::{filtered-toctree}
:caption: Disk encryption
:titlesonly:

disk-encryption/index
:exclude:Optional page <optional-page>
:::
```

`toc_filter_exclude` is a global configuration list. An entry is excluded when its prefix tag occurs in that list; tags can prefix the whole entry (`:exclude:page`) or the target inside an explicit-title entry (`Title <:exclude:page>`).[^filtered-readme]

Important limits:

- Filtering is static at parse time, not selected by the page currently being rendered.
- It filters **entries**, not captions, and has no nested-caption model.
- It is not merely an HTML/sidebar filter. Excluded lines are removed before Sphinx's native directive records the toctree, so those documents can become “not included in any toctree” and can also disappear from single-file output such as LaTeX/PDF. The probe below confirmed both the warning and the LaTeX absence.[^filtered-source]
- `:hidden:`, `:titlesonly:`, `:maxdepth:`, and `:caption:` retain native behavior; none repairs nested-caption propagation.

## Interaction with Sphinx's resolved toctree and Canonical/Furo

The exact Sphinx 7.4.7 resolver explains the result:[^sphinx-resolver]

1. `global_toctree_for_doc()` resolves toctrees from `env.master_doctree`—the root document—not each nested index page independently.
2. `_resolve_toctree()` creates a `nodes.title` caption only from the toctree node passed to it. For the global sidebar, those are the root document's toctrees.
3. Recursive `_entries_from_toctree()` calls insert a child toctree's **entries** and remove the child toctree node. They never create or insert its caption.
4. Thus consecutive captioned toctrees on a nested index render captions in that page's body, while only root-document captions survive into the global sidebar.

Furo then calls Sphinx's `toctree` context function with `collapse=False`, `titles_only=True`, `maxdepth=-1`, and `includehidden=True`. Its navigation post-processing adds expander controls and `current`/`current-page` classes; it does not recover captions or select a different toctree for the active branch. `titles_only=True` also means ordinary MyST section headings do not become sidebar captions.[^furo-source]

Canonical's installed theme has `inherit = furo`, so it uses this same navigation path. Furo styles `.sidebar-tree .caption`, while Canonical adds its partition border specifically to `.sidebar-tree > p.caption`. Therefore even a future nested caption inserted below a list item would not automatically receive Canonical's direct-child partition styling, although Furo's general caption styling would apply.[^canonical-theme]

## Disposable validation probe

A temporary MyST project was built with the target's exact installed Sphinx, extensions, Furo, and `canonical_sphinx`. The fixture had:

- one hidden root toctree captioned `Root caption`;
- a child index with a native toctree captioned `Native child caption`;
- a filtered toctree captioned `Filtered child caption` and one `:exclude:` entry;
- a structured `domain` containing `Structured slice`;
- three leaf documents.

The Canonical package was copied into the temporary directory solely because its configuration opens its installed LaTeX template with mode `r+`; this avoided any write access to the target. The only warning suppression was `git.subprocess_error`, because the temporary fixture was not a Git checkout. Both builders ran with `-W` (warnings as errors). No target file was built or edited.

| Observation | dirhtml result | LaTeX result |
| --- | --- | --- |
| Build status | 0 | 0 |
| Root caption | Present in sidebar | Present in `.tex` |
| Native child caption | Present in body, **absent from sidebar** | Absent; native single-file toctree expansion applies |
| Filtered child caption | Present in body, **absent from sidebar** | Absent; same native behavior |
| Structured slice | One body `.domain-list`, **zero in sidebar** | Present as body LaTeX content |
| Excluded leaf | Absent from body and sidebar | Absent from `.tex` |

An initial run without orphan metadata on the exclusively filtered-out leaf failed both builds with `document isn't included in any toctree`. Adding `orphan: true` to that leaf produced the passing results above. This confirms that filtered-toctree can affect hierarchy and PDF inclusion, not just visual navigation.

Sphinx documents the underlying output distinction: multi-file builders such as HTML render toctrees as hyperlinks, whereas single-file builders such as LaTeX replace them with the referenced documents' content.[^sphinx-toctree-docs] The LaTeX probe validates generation of `.tex`, not a final XeLaTeX PDF.

## Can configuration or composition meet the requirement?

| Candidate | Result |
| --- | --- |
| Add `:caption:` to nested native toctrees | Body captions only; child captions are discarded during global resolution. |
| Replace nested `toctree` with `filtered-toctree` | Same caption result; adds only static entry removal. |
| Compose `domain`/`slice` with real toctrees | Grouped accessible body links plus normal navigation, but no sidebar captions and duplicated authoring. |
| Use ordinary MyST headings as equivalent captions | Furo requests `titles_only=True`, so these headings do not become global-sidebar captions. |
| Add more captioned root toctrees | Root captions render, but from the same root doctree for every page; this is not contextual to the active nested branch. |
| Change Furo collapse/depth options | Furo hardcodes the relevant call, and caption loss has already occurred in Sphinx before Furo post-processing. |
| Use `html_sidebars` patterns | Sphinx can select sidebar templates by document name, but this does not alter the resolved toctree. Hard-coded per-branch captions in custom templates would be new template work and a second navigation source, not composition of these extensions.[^html-sidebars] |

Accordingly, **no configuration or composition of the evaluated extensions achieves contextual nested captions without additional integration code**. The disabled structured-toc snippet should not be revived for this purpose.

## HTML, PDF, and maintenance implications

### HTML

- Native and filtered child captions are valid page-body output but do not satisfy the sidebar requirement.
- Structured output has different semantics and styling (`nav.domain-list` and slice `span` labels), not the home-page `p.caption` presentation.
- Canonical/Furo's current-page classes control expansion/highlighting, not which captions exist.
- Any later integration must check both Furo's generic caption rule and Canonical's direct-child partition rule rather than assuming nested markup inherits the complete home-caption appearance.[^canonical-theme]

### PDF

- Native and filtered toctrees retain native LaTeX behavior; there is no PDF sidebar requirement.
- Filtering can remove a document from the toctree hierarchy and hence from LaTeX/PDF, and can fail warning-as-error builds unless the document is included elsewhere, marked orphaned, or excluded.
- Structured domains have explicit LaTeX visitors and produced warning-free body lists in the probe, but they are additional body content, not toctree captions. Composing them with native toctrees requires checking for unwanted duplication in the final PDF.
- A final target PDF still needs validation after any future implementation; this research did not run XeLaTeX or the target's `make pdf` (`docs/Makefile:176`).

### Maintenance

- Structured-toc encourages a second, independent link hierarchy if used beside real toctrees. Its global reference-visitor override and every-page CSS are also a broader footprint than the unmet sidebar need justifies.[^structured-source]
- Filtered-toctree's parse-time removal can change navigation, orphan warnings, previous/next relationships, and single-file inclusion; it should not be treated as an HTML-only presentation filter.
- Both packages currently constrain Sphinx to 7.x, so retaining them affects Sphinx upgrade planning. The target's unpinned `sphinx` requirement does not remove those package constraints.[^package-metadata]
- Installed `canonical-sphinx` logs that it is deprecated and will be removed from the Sphinx Stack in favor of Ulwazi. Furo also labels sidebar customization unstable. A new sidebar integration would therefore need a compatibility test matrix and should avoid unnecessary dependence on theme internals.[^maintenance-theme]

## Uncertainties and boundaries

- The historical reason for “isn't quite working yet” is not recorded in the inspected target commits; no more specific failure is inferred here.
- No full target HTML or PDF build was run, and no final PDF was generated. Findings rest on installed primary source, official documentation/repositories, target history, and the disposable dirhtml/LaTeX probe.
- The probe covered the decisive shared Canonical/Furo path and both extensions together. It did not exercise every target page or browser viewport; those remain implementation-time validation tasks.

## Sources

[^target-config]: Target read-only inspection: `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs/requirements.txt`, `docs/conf.py`, `docs/index.md`, `docs/how-to/installation/index.md`, and `docs/how-to/system-management/index.md`, at commit `d3d7f9e83514173c10497a601b44be9ea350d883`.

[^experiment-history]: Target Git history and diffs: [`74d4f4f0`](https://github.com/canonical/ubuntu-os-documentation/commit/74d4f4f0efa7e72f7389101cca186d38f3f0e8bc), [`ea60c83b`](https://github.com/canonical/ubuntu-os-documentation/commit/ea60c83be1299279091718a55e296eb217874ed4), [`09db1b04`](https://github.com/canonical/ubuntu-os-documentation/commit/09db1b0407728db4ced730634be16b44bd6423d0), and [`05e7684b`](https://github.com/canonical/ubuntu-os-documentation/commit/05e7684b8a3a0e2636c5ce7a094e31e74c930b92).

[^package-metadata]: Installed `sphinx_structured_toc-0.2.1.dist-info/METADATA:681-700` and `sphinx_filtered_toctree-0.1.0.dist-info/METADATA:1-10` in the target `docs/.venv`; PyPI JSON for [`sphinx-structured-toc`](https://pypi.org/pypi/sphinx-structured-toc/json) and [`sphinx-filtered-toctree`](https://pypi.org/pypi/sphinx-filtered-toctree/json).

[^structured-docs]: Official [`sphinx-structured-toc` home page](https://canonical-sphinx-structured-toc.readthedocs-hosted.com/), especially “Note that this is independent of Sphinx's toctrees.”

[^structured-usage]: Official [`Installation and usage`](https://github.com/canonical/sphinx-structured-toc/blob/6f01b798a0d67e0143a767369803bd15a3d9bbf2/docs/installation-and-usage.rst) and [`Reference`](https://github.com/canonical/sphinx-structured-toc/blob/6f01b798a0d67e0143a767369803bd15a3d9bbf2/docs/reference.rst).

[^structured-source]: Installed `sphinx_structured_toc/__init__.py:43-100`, `directives.py:14-157`, and `html.py:12-91`; upstream pinned source at commit [`6f01b798`](https://github.com/canonical/sphinx-structured-toc/tree/6f01b798a0d67e0143a767369803bd15a3d9bbf2).

[^structured-latex]: Installed `sphinx_structured_toc/latex.py:8-29`; official [`Reference`](https://github.com/canonical/sphinx-structured-toc/blob/6f01b798a0d67e0143a767369803bd15a3d9bbf2/docs/reference.rst), “The extension can only apply ARIA attributes to HTML output.”

[^filtered-source]: Installed `sphinx_filtered_toctree/directive.py:28-60` and `__init__.py:34-40`; upstream pinned [`directive.py`](https://github.com/canonical/sphinx-filtered-toctree/blob/ae77557f24ed5f8e5e3eb0c24acf5ad7d0a58655/sphinx_filtered_toctree/directive.py) and [`__init__.py`](https://github.com/canonical/sphinx-filtered-toctree/blob/ae77557f24ed5f8e5e3eb0c24acf5ad7d0a58655/sphinx_filtered_toctree/__init__.py).

[^filtered-readme]: Official [`sphinx-filtered-toctree` README](https://github.com/canonical/sphinx-filtered-toctree/blob/ae77557f24ed5f8e5e3eb0c24acf5ad7d0a58655/README.md) and integration example [`index.rst`](https://github.com/canonical/sphinx-filtered-toctree/blob/ae77557f24ed5f8e5e3eb0c24acf5ad7d0a58655/tests/integration/example/index.rst).

[^sphinx-resolver]: Sphinx 7.4.7 [`sphinx/environment/adapters/toctree.py`](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/sphinx/environment/adapters/toctree.py), especially `global_toctree_for_doc()` (installed lines 63-100), `_resolve_toctree()` caption creation (102-190), and recursive sub-toctree handling (195-260). The installed target copy was checked directly.

[^sphinx-toctree-docs]: Official Sphinx [`toctree` directive documentation](https://www.sphinx-doc.org/en/master/usage/restructuredtext/directives.html#directive-toctree): document hierarchy, `:caption:`, `:hidden:`, `:includehidden:`, orphan warnings, and HTML versus single-file builder behavior.

[^furo-source]: Furo 2025.12.19 [`__init__.py`](https://github.com/pradyunsg/furo/blob/2025.12.19/src/furo/__init__.py#L117-L130) and [`navigation.py`](https://github.com/pradyunsg/furo/blob/2025.12.19/src/furo/navigation.py); installed copies checked directly.

[^canonical-theme]: Installed `canonical_sphinx/theme/theme.conf` (`inherit = furo`) and `canonical_sphinx/theme/static/custom.css:377-390`; Furo 2025.12.19 `styles/furo.css`, `.sidebar-tree .caption` rule.

[^myst]: Official MyST Parser [`Roles and Directives`](https://myst-parser.readthedocs.io/en/latest/syntax/roles-and-directives.html), including directive options, roles, and nested fences.

[^html-sidebars]: Official Sphinx [`html_sidebars`](https://www.sphinx-doc.org/en/master/usage/configuration.html#confval-html_sidebars) and Furo [`Changing sidebar elements`](https://pradyunsg.me/furo/customisation/sidebar/).

[^maintenance-theme]: Installed `canonical_sphinx/config.py:131-134`; Furo [`Changing sidebar elements`](https://pradyunsg.me/furo/customisation/sidebar/), including its instability warning.
