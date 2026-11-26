# Why do nested toctree captions disappear from the left sidebar?

Type: research
Status: resolved
Blocked by:

## Question

Determine how Sphinx, `canonical_sphinx`, and its Furo-derived theme construct the left global navigation sidebar, and why toctree captions currently appear from the home page but not from deeply nested index pages. Assess whether native Sphinx configuration, toctree syntax, or a minimal target-theme customization can show nested captions only for the active page or branch while reusing the existing caption style. Identify relevant HTML and PDF behavior and cite primary source code or documentation.

## Answer

Sphinx 7.4.7 constructs Furo's global navigation from the root document's toctrees. It preserves their captions, but recursive expansion inserts nested toctree entries and removes the nested nodes without copying their captions. Furo already requests unlimited depth, hidden entries, and an uncollapsed tree; `canonical_sphinx` inherits this behavior. Native syntax/configuration therefore cannot restore nested sidebar captions, and `sphinx-structured-toc` does not integrate with global navigation.

A small HTML-only target customization is viable: override `sidebar/navigation.html` and use an `html-page-context` helper to add labels only for the active page/ancestor branch, reusing Sphinx/Furo caption markup and avoiding duplicate links. Dirhtml follows the same path. Keeping the change HTML-only preserves LaTeX/PDF behavior; existing headings and native toctree hierarchy should not be removed merely to produce sidebar captions.

[Full evidence, reproduction results, sources, and validation caveats](../research/01-native-sidebar-caption-behavior.md).
