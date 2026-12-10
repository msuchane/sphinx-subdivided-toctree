# sphinx-subdivided-toctree

Native nested toctree captions and group dividers for Sphinx HTML sidebars.

This Sphinx extension renders native, non-root toctree `:caption:` labels as
caption groups inside the left global navigation. It also marks the last item
in each nonempty captioned group with a structural class so themes can draw a
group-ending divider. Bundled CSS draws dividers between toctree groups, without
a trailing rule after the final group, for the Canonical/Furo and Ulwazi themes.

## Installation

Install directly from GitHub. Pin the dependency to the full 40-character
commit SHA of a public commit, rather than a branch, tag, or abbreviated hash,
so that repeated installations use the same source.

For example, add this requirement to your project's requirements file:

```text
sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@8a02c1812ab83161903b76ce4ce39337b1e2b36d
```

Replace the example SHA with the full commit SHA that your project has selected
and validated. The package requires Python 3.10 or newer and Sphinx
`>=7.1,<10`; the verified combinations are listed under
[Compatibility](#compatibility).

For development, clone the repository and install it in editable mode:

```console
python -m pip install -e .
```

## Activation and configuration

Activate the extension in your Sphinx `conf.py`:

```python
extensions = ["sphinx_subdivided_toctree"]
```

Keep any other extensions your project needs in that list. In particular, the
MyST examples below also require `myst_parser` in `extensions` and the
`myst-parser` package installed.

The bundled stylesheet is enabled by default. The default setting is equivalent
to:

```python
subdivided_toctree_css = True
```

When enabled on an HTML build, Sphinx copies and links
`subdivided_toctree.css`. The setting has HTML rebuild semantics, so changing it
triggers a rebuild of the HTML output. See
[CSS opt-out and custom themes](#css-opt-out-and-custom-themes) to disable only
the stylesheet.

## Native non-root MyST captions

Put ordinary MyST `toctree` directives with `:caption:` options in a document
below the root document. For example, the root `index.md` can include a guide:

````markdown
# Home

```{toctree}
:maxdepth: 2

guide/index
```
````

The non-root `guide/index.md` then defines caption groups in its navigation
submenu:

````markdown
# Guide

```{toctree}
:caption: Getting started
:titlesonly:

install
configure
```

```{toctree}
:caption: Reference

api
External example <https://example.com>
```
````

The extension inserts **Getting started** and **Reference** into the Guide
submenu in the left global navigation. These are sidebar captions, not MyST
headings or in-page section titles. A caption on the root document's toctree
retains Sphinx's native behavior and is not moved or duplicated.

### Caption and group behavior

After strict navigation alignment succeeds, the extension:

- Inserts one caption before the consecutive entries contributed by each
  included, nonempty, captioned, non-root source toctree.
- Preserves source ordering, repeated captions, duplicate entries, custom
  titles, internal links, and external URLs.
- Adds `submenu-caption-group-end` to the last original navigation item in each
  nonempty captioned group, preserving that item's existing classes.
- Leaves uncaptioned groups without a caption or group-end marker. Their entries
  still participate in positional alignment.
- Includes `:hidden:` groups only when the theme requests hidden entries through
  Sphinx's `includehidden` navigation option. Otherwise, hidden groups are
  excluded from alignment and receive no generated caption or marker.
- Leaves empty captioned groups without generated markup or a group-end marker.
- Preserves the existing navigation list rather than splitting it into separate
  lists.

Root captions, article bodies, breadcrumbs, current-page state, and non-HTML
output are not changed by this caption insertion.

## CSS opt-out and custom themes

To keep caption insertion, fail-closed warnings, and structural classes while
disabling the bundled stylesheet, set:

```python
subdivided_toctree_css = False
```

With this setting, the extension neither copies nor links its bundled CSS.
Navigation structure and warnings are otherwise the same as with CSS enabled.

Custom themes can style the generated markup through these structural classes:

| Selector | Meaning |
| --- | --- |
| `li.toctree-caption` | A generated sidebar caption item. |
| `p.caption` | The caption paragraph inside that item. |
| `span.caption-text` | The caption text. |
| `li.submenu-caption-group-end` | The last original item in a nonempty captioned group. |

The bundled stylesheet contains rules only for Canonical/Furo and Ulwazi.
Disabling it allows a theme to provide its own presentation; it does not imply
that the extension supports arbitrary theme markup.

## Fail-closed behavior and limitations

Before changing a submenu, the extension compares its direct navigation entries
with the source document's raw toctrees. The entries must match exactly in
number, order, and target URL, including uncaptioned groups and builder-generated
relative URLs.

The extension emits an actionable warning and returns the affected submenu
unchanged when it finds:

- Ambiguous inclusion, such as more than one matching navigation item for the
  same captioned document (`subdivided_toctree.ambiguous`).
- Nonempty source entries without a direct navigation list.
- A different number of rendered and source entries.
- An entry whose position or target does not match the source toctrees.

The latter three alignment failures use the `subdivided_toctree.alignment`
warning category. On every failure path, no captions or group-end markers are
added to the affected submenu.

Conditional or transformed navigation is unsupported unless this strict
alignment succeeds. In particular, extensions or theme code that filter,
reorder, duplicate, rewrite, remove, or add navigation entries can cause the
submenu to be left unchanged. Compatibility with arbitrary themes or
toctree-transforming extensions is not claimed.

## Compatibility

The package metadata permits Python 3.10 or newer and Sphinx `>=7.1,<10`, but
that range is not a claim that every combination is supported. The following
table lists only combinations whose CI jobs passed in
[CI run 1](https://github.com/msuchane/sphinx-subdivided-toctree/actions/runs/46910907830).
Failed or unrun cells are not listed as verified.

| Python | Sphinx | MyST | Theme stack | HTML builders | CI coverage |
| --- | --- | --- | --- | --- | --- |
| 3.10 | 7.1.2 | 4.0.1 | Canonical/Furo | `html`, `dirhtml` | Warning-free fixture builds |
| 3.12 | 7.4.7 | 4.0.1 | Canonical/Furo and Ulwazi | `html`, `dirhtml` | Full fixture suite |
| 3.13 | 7.4.7 | 4.0.1 | Canonical/Furo and Ulwazi | `html`, `dirhtml` | Full fixture suite |
| 3.14 | 7.4.7 | 4.0.1 | Canonical/Furo and Ulwazi | `html`, `dirhtml` | Full fixture suite |
| 3.14 | 9.2.0 | 5.2.0 | Canonical/Furo and Ulwazi | `html`, `dirhtml` | Fixture suite; one pinned-stack assertion deselected |

The CI theme stack uses Canonical Sphinx 0.7.1, Furo 2025.12.19, Ulwazi 1.0.3,
and sphinx-basic-ng 1.0.0b2. Ulwazi itself requires Python 3.11.5 or newer, so
it is not included in the Python 3.10 floor job. MyST 4.0.1 requires Sphinx
`<9`; the Sphinx 9 job therefore uses MyST 5.2.0. Its single deselected test is
the assertion that deliberately checks the pinned Sphinx 7.4.7 Ulwazi stack.

No compatibility with arbitrary themes or toctree-transforming extensions is
claimed beyond the verified behavior described above.

## License and provenance

This package is licensed under **GPL-3.0-only**. See [LICENSE](LICENSE) for the
full license text.

[NOTICE](NOTICE) records the implementation's provenance, attribution, and
modification notices. The implementation originated as part of this extension
effort and was temporarily exercised in the `unified-ubuntu-documentation`
project, branch `submenu-captions`, before consolidation into this package. The
notice preserves the applicable CC BY-SA 4.0 source history and attribution;
selecting GPL-3.0-only for this consolidated work does not erase that history.
