# Why nested toctree captions disappear from the left sidebar

## Conclusion

Nested captions are dropped by **Sphinx's global-toctree resolver**, not by MyST, `canonical_sphinx`, Furo's HTML post-processing, or a target configuration option. Sphinx preserves captions on the root document's own toctrees. When it recursively expands toctrees declared in referenced documents, it inserts their entries but removes the nested toctree nodes without copying their captions.

Consequently:

- Native `:caption:` syntax is valid and produces captions in a nested index page's **article body**, but native Sphinx/Furo configuration cannot make those captions appear in the **global left navigation**.
- Root-document captions are included in the global navigation rendered on every page, not just on the home page.
- A small **HTML-only target customization** can add contextual captions: override Furo's `sidebar/navigation.html` through the existing `templates_path`, and supply active-page/branch caption data through an `html-page-context` helper. This is not achievable by merely changing `html_sidebars`, `html_theme_options`, or toctree options.
- The helper should reuse Sphinx's caption markup/rendering inside `.sidebar-tree`; Furo and `canonical_sphinx` already style that markup. It must filter to the active page or ancestor branch and avoid duplicating the links already present in Furo's global tree.
- `sphinx-structured-toc` 0.2.1 does not integrate with Sphinx's global toctree or Furo navigation. It can render grouped link lists in the article body and LaTeX, but it does not solve the sidebar problem.
- An HTML-only helper/template leaves LaTeX/PDF behavior unchanged. Dirhtml uses the same navigation path; any helper must use the active builder's URL generation rather than hard-code `.html` links.

## Scope and primary-source versions

The target virtual environment contains:

- Sphinx **7.4.7**
- Furo **2025.12.19**
- `canonical_sphinx` **0.7.1**
- `sphinx-structured-toc` **0.2.1**

These versions are recorded in the corresponding `*.dist-info` directories under:

`/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs/.venv/lib/python3.14/site-packages/`

Below, **target** means `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/docs`, and **site-packages** means the path above. Installed source was inspected directly; versioned upstream links are provided where available.

## How the left navigation is constructed

### 1. Sphinx records each toctree and its caption

The `toctree` directive stores `caption`, `hidden`, `includehidden`, `maxdepth`, and `titlesonly` on an `addnodes.toctree` node. The environment collector copies those nodes into `env.tocs` and records document relationships in `env.toctree_includes`.

Evidence:

- Installed `sphinx/directives/other.py`, lines 55–85.
- Installed `sphinx/environment/collectors/toctree.py`, lines 60–114.
- Installed `sphinx/environment/adapters/toctree.py`, lines 27–40.
- [Sphinx 7.4.7 toctree documentation](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/doc/usage/restructuredtext/directives.rst) documents `:caption:`, `:titlesonly:`, `:hidden:`, and `:includehidden:`.

### 2. The HTML builder exposes a page-specific global `toctree()` callable

For each page, `StandaloneHTMLBuilder.handle_page()` binds the template variable `toctree` to `_get_local_toctree(pagename, ...)`. Despite that method name, it calls `global_toctree_for_doc()` for the current page and renders the result as a partial HTML fragment.

Evidence:

- Installed `sphinx/builders/html/__init__.py`, lines 950–956 and 1039.
- [Sphinx 7.4.7 templating documentation](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/doc/development/html_themes/templating.rst) defines `toctree` as the **global** tree containing the current page and lists only `collapse`, `maxdepth`, `titles_only`, and `includehidden` arguments. There is no argument for selecting another root document or a local branch.

### 3. Furo requests the complete global tree and adds expander controls

Furo's `html-page-context` handler computes `furo_navigation_tree` by calling:

```python
toctree(
    collapse=False,
    titles_only=True,
    maxdepth=-1,
    includehidden=True,
)
```

It then parses the resulting HTML with BeautifulSoup, adds expander checkboxes and `current-page` classes, and returns HTML. Its `sidebar/navigation.html` simply places that string inside `<div class="sidebar-tree">`.

Evidence:

- Installed `furo/__init__.py`, lines 117–130 and 203–230; [versioned upstream source](https://github.com/pradyunsg/furo/blob/2025.12.19/src/furo/__init__.py#L117-L130).
- Installed `furo/navigation.py`, lines 19–83.
- Installed `furo/theme/furo/sidebar/navigation.html`, lines 1–3.
- Installed `furo/theme/furo/theme.conf`, lines 5–14, includes `sidebar/navigation.html` in the left sidebar.

This rules out depth, hidden-entry handling, and Furo's checkbox transformation as the cause: Furo explicitly asks for unlimited depth, hidden entries, and an uncollapsed tree.

### 4. `canonical_sphinx` inherits Furo without replacing navigation

The installed Canonical theme has only `inherit = furo` in `theme.conf`. Its `page.html` extends `furo/page.html`; neither it nor the target's `_templates/page.html` replaces the left-navigation block or `sidebar/navigation.html`.

Evidence:

- Installed `canonical_sphinx/theme/theme.conf`, lines 1–2.
- Installed `canonical_sphinx/theme/templates/page.html`, lines 1–10.
- Target `conf.py`, lines 159–164, already sets `templates_path = ["_templates"]`.
- Target `_templates/` contains `header.html`, `page.html`, and `footer.html`, but no navigation override.

## Exact reason nested captions disappear

`global_toctree_for_doc()` starts only from toctrees in `env.master_doctree`—the root document—and resolves each one for the current page. `_resolve_toctree()` explicitly turns the **current toctree node's** caption into a `nodes.title` and appends it to the returned `compact_paragraph`.

The recursive path is different. `_entries_from_toctree()` finds each nested `sub_toc_node`, recursively inserts only the entries returned for that node, and then executes:

```python
sub_toc_node.parent.remove(sub_toc_node)
```

It never reads `sub_toc_node['caption']` and never calls the caption-construction block in `_resolve_toctree()` for that nested node. This is why a nested caption survives when that page's own article body is resolved directly, but disappears when the same toctree is reached recursively from the root document.

Primary evidence:

- Root-only starting point: installed `sphinx/environment/adapters/toctree.py`, lines 63–99; [upstream](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/sphinx/environment/adapters/toctree.py#L63-L99).
- Direct-caption construction: lines 165–177; [upstream](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/sphinx/environment/adapters/toctree.py#L165-L177).
- Nested-entry insertion and caption-losing removal: lines 238–260; [upstream](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/sphinx/environment/adapters/toctree.py#L238-L260).
- Sphinx's HTML writer turns such a title in a toctree `compact_paragraph` into `<p class="caption" role="heading"><span class="caption-text">...`: installed `sphinx/writers/html5.py`, lines 468–475.

### Disposable reproduction against the installed versions

A five-page temporary dirhtml project used two root captions and two captions in `section/index.rst`. It was built with the target environment's Sphinx 7.4.7 and Furo 2025.12.19, using `--fail-on-warning`. The build succeeded. BeautifulSoup inspection produced:

| Page | `.sidebar-tree .caption-text` | `article .caption-text` |
|---|---|---|
| `index.html` | `Root group A`, `Root group B` | none (both root toctrees were hidden) |
| `section/index.html` | `Root group A`, `Root group B` | `Nested group A`, `Nested group B` |
| `section/one/index.html` | `Root group A`, `Root group B` | none |

This confirms both the root-cause analysis and that root captions are not home-page-only. The fixture and output were confined to `/tmp`; the target project was not built or edited.

## What native syntax and configuration can—and cannot—do

| Approach | Result | Assessment |
|---|---|---|
| Add `:caption:` to nested toctrees | Caption is stored and rendered in the nested page body; recursive global navigation drops it | Necessary input for one customization design, but not sufficient by itself |
| Use consecutive captioned toctrees | Each direct toctree gets its own body caption; root-document captions are concatenated into the global result | Native authoring option; nested sidebar still needs customization |
| `:hidden:` / `:includehidden:` | Controls body visibility and whether hidden entries are included in navigation | Not the cause; Furo already passes `includehidden=True` |
| `:titlesonly:` / Furo `titles_only=True` | Suppresses section headings within referenced documents, retaining document titles and sub-toctrees | Explains why ordinary nested Markdown headings do not become sidebar captions |
| `maxdepth` / `collapse` | Prunes or collapses branches | Cannot restore discarded captions; Furo already requests unlimited, uncollapsed output |
| Ordinary headings before toctrees | Remain valid body/PDF headings; omitted from Furo's global tree by `titles_only=True` | Can serve as source labels for a custom active-branch renderer without changing body/PDF semantics |
| `html_sidebars` | Selects sidebar templates for page patterns | Does not change global-toctree resolution or recover nested captions |
| Template `{{ toc }}` | Local table of contents for the current page | Not a source of local toctree captions: `document_toc()` is for sections, and the HTML writer skips embedded toctree nodes |

Sources for the last two rows:

- [Sphinx 7.4.7 `html_sidebars` documentation](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/doc/usage/configuration.rst).
- Installed `sphinx/environment/adapters/toctree.py`, lines 43–60, and `sphinx/writers/html5.py`, lines 731–734.

Replacing `titles_only=True` with `False` in a custom navigation template would expose section headings globally rather than only in the active branch, and would not give them toctree-caption markup. It therefore does not meet the contextual or styling requirements.

## Minimal target-theme customization assessment

### Supported seam

Furo officially supports overriding individual sidebar fragments through `templates_path`; the target already has the required setting. A target `_templates/sidebar/navigation.html` can retain `{{ furo_navigation_tree }}` and add or alter only the contextual branch.

- [Furo: Changing sidebar elements](https://pradyunsg.me/furo/customisation/sidebar/) recommends `templates_path` for a specific sidebar element and `html_sidebars` for larger structural changes. It also marks this customization interface unstable, so upgrades require regression checks.
- [Sphinx 7.4.7 HTML theme development](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/doc/development/html_themes/index.rst) documents template lookup and adding a custom template function through `html-page-context`.

### Required behavior—not template-only

A small Python helper is still required because the two available template values have fixed semantics:

- `toctree()` always starts at the root document and has no branch/local-root argument.
- `toc` is the current page's section TOC, not rendered local toctrees with captions.

The helper should:

1. Identify the current document and, when it has no relevant groups, the nearest appropriate ancestor. Sphinx's `TocTree.get_toctree_ancestors()` exposes the document relationship needed for this selection (`sphinx/environment/adapters/toctree.py`, lines 478–518).
2. Read captions only from that active document/branch, or map existing section headings to their contained toctrees if ordinary headings are chosen as the authoring syntax.
3. Insert caption markup into, or replace the relevant part of, the active branch rather than appending every nested page's captions or blindly duplicating the global tree's links.
4. Use the active HTML builder for partial rendering and relative URLs.

The exact merge/deduplication strategy needs a follow-up prototype; the source research does not establish that merely appending fully resolved local toctrees is acceptable, because that would repeat links already in `furo_navigation_tree`.

### Existing styling can be reused

Sphinx's native caption markup is `<p class="caption" role="heading"><span class="caption-text">...`. Furo styles `.sidebar-tree .caption` and `.sidebar-tree :not(.caption) > .caption-text` with its caption font size, muted color, bold weight, uppercase transform, margin, and padding.

- Furo's original Sass is embedded in the installed `furo.css.map` as `components/_sidebar.sass`; the compiled rule is in `furo.css`.
- [Versioned Furo Sass source](https://github.com/pradyunsg/furo/blob/2025.12.19/src/furo/assets/styles/components/_sidebar.sass).
- Installed `canonical_sphinx/theme/static/custom.css`, lines 376–388, adds separators for stacked top-level lists and `.sidebar-tree > p.caption`.

A helper emitting the native elements under `.sidebar-tree` therefore reuses the existing home-page caption presentation. If contextual captions are nested inside list items rather than direct children of `.sidebar-tree`, Furo's general caption style still applies, but Canonical's direct-child top-level border does not; visual placement must be checked rather than assumed identical.

### Authoring-syntax implication for the representative migration

Target `how-to/system-management/index.md`, lines 11–57, currently uses ordinary `##` headings followed by separate uncaptioned toctrees. Converting those headings directly to `:caption:` changes the body heading into a caption paragraph and removes a section heading that LaTeX would otherwise include. Keeping the heading and adding a caption duplicates the visible label in the HTML body.

The least disruptive choice may therefore be for the HTML helper to treat the existing section headings as caption labels. If genuine `:caption:` syntax is preferred, the representative migration must explicitly decide how to avoid duplicate HTML labels without losing PDF section structure. This is a migration/PDF issue, not a sidebar styling issue.

## `sphinx-structured-toc` assessment

The installed extension registers custom `Domain`, `Slice`, and `SliceItem` nodes, `domain` and `slice` directives, HTML and LaTeX visitors, a `doctree-resolved` transform, and CSS. Its LaTeX visitor writes each slice as a bold label followed by an `itemize` list.

It does **not**:

- create `addnodes.toctree` nodes or call `note_toctree()`;
- update `env.toctree_includes`;
- connect to `html-page-context`;
- alter Furo's `furo_navigation_tree`.

Evidence:

- Installed `sphinx_structured_toc/__init__.py`, lines 43–99.
- Installed `sphinx_structured_toc/directives.py`, lines 14–93.
- Installed `sphinx_structured_toc/latex.py`, lines 8–30.
- Target `conf.py`, lines 317–350, enables `sphinx_structured_toc`; target `index.md`, lines 110–136, contains only a commented-out example.

It is therefore useful for accessible grouped **body** links, but it is not an existing sidebar-caption implementation. Replacing native toctrees with it would also remove hierarchy information used for navigation, previous/next links, orphan checks, and LaTeX document assembly. A safe design would retain native toctrees for hierarchy and not expect this extension to populate the sidebar.

## Dirhtml implications

`DirectoryHTMLBuilder` subclasses `StandaloneHTMLBuilder`, so the same context callable, root-only global resolution, and nested-caption loss apply. The disposable reproduction above used dirhtml and confirmed this directly.

- Installed `sphinx/builders/dirhtml.py`, lines 19–43.
- Installed `sphinx/environment/adapters/toctree.py`, lines 186–191, resolves references through `builder.get_relative_uri()` for the current page.
- Installed `furo/__init__.py`, lines 182–200 and 261–268, explicitly handles/supports dirhtml.

A customization should reuse `env.resolve_toctree()`/`builder.render_partial()` or `pathto`/builder URI methods as appropriate. Hard-coded `.html` URLs would regress dirhtml. A template/helper restricted to `html-page-context` does not alter Furo's existing dirhtml canonical-URL correction.

## LaTeX/PDF implications

Sphinx's official toctree documentation distinguishes multi-file builders such as HTML from single-file builders such as LaTeX: HTML treats a toctree as hyperlinks, whereas LaTeX replaces it with the referenced documents' content. The installed implementation does this in `inline_all_toctrees()` by replacing each toctree node with `start_of_file` subtrees.

- [Sphinx 7.4.7 toctree documentation](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/doc/usage/restructuredtext/directives.rst).
- Installed `sphinx/util/nodes.py`, lines 410–446.
- Installed `sphinx/builders/latex/__init__.py`, lines 297–333 and 343–370. The first captioned toctree in the LaTeX start document can supply the PDF table-of-contents title; nested captions are not headings introduced by `inline_all_toctrees()`.

A second disposable build used the same root/nested caption pattern with the installed LaTeX builder and `--fail-on-warning`. It succeeded. In the generated `.tex`, the root caption was present as contents metadata, the nested caption was absent, and the nested documents' actual section content was inlined. This was a LaTeX-generation check, not a full `latexpdf` run.

Practical consequences:

- Keep sidebar changes in HTML templates and the `html-page-context` event; they then have no LaTeX/PDF path to affect.
- Do not remove ordinary section headings or replace hierarchy-defining native toctrees merely to make HTML sidebar captions appear. Either action can change PDF structure.
- Adding `:caption:` to an existing nested native toctree does not itself add a LaTeX heading, but removing an existing Markdown heading in favor of that caption does remove one.
- If `sphinx-structured-toc` is used for body link lists, its dedicated LaTeX visitors preserve a printable list, but those lists still do not define Sphinx's document hierarchy. Their output needs the project's normal warning-as-error PDF validation.

## Recommended direction and remaining validation

Use native toctrees to retain document hierarchy, and implement the eventual solution as a **small HTML-only target sidebar customization**, not a new global navigation scheme. A template override plus an `html-page-context` helper can select only the current page/nearest ancestor's labels and emit Furo-compatible caption markup. Existing headings are the least disruptive candidate labels; genuine nested `:caption:` values are also available if the body/PDF migration tradeoff is resolved deliberately.

No upstream Sphinx or Furo change is needed for this approach, and `sphinx-structured-toc` need not be extended for the sidebar.

Before implementation is considered validated, test:

1. A nested index and a descendant leaf, ensuring only the active page/branch receives labels and no links are duplicated.
2. Home-page caption separators versus nested placement in desktop and mobile sidebars.
3. Both `html` and `dirhtml`, including relative URLs from deeply nested pages.
4. LaTeX and full PDF generation with warnings treated as errors, checking that existing section headings and body content remain intact.
5. A Furo/`canonical_sphinx` upgrade, because Furo marks sidebar customization as unstable.

## Uncertainty

The source and disposable builds establish the caption loss and available seams conclusively for the installed versions. They do not establish the best visual merge point within Furo's existing branch markup, and no full PDF/`latexpdf` build or browser layout test was run. Those are implementation-prototype checks, not blockers to the native-behavior conclusion.
