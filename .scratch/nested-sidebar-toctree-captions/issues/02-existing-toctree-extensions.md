# Can existing toctree extensions provide nested sidebar captions?

Type: research
Status: resolved
Blocked by:

## Question

Evaluate the existing infrastructure in `unified-ubuntu-documentation`, especially `sphinx-structured-toc` and `sphinx-filtered-toctree`, as a way to produce contextual captions in the left global navigation sidebar for deeply nested index pages. Determine their actual capabilities, authoring syntax, interaction with Sphinx’s resolved toctree and the canonical/Furo sidebar, limitations, and maintenance implications. Consider whether composing or configuring an existing extension is sufficient without requiring an upstream change. Use primary sources and the disabled `sphinx-structured-toc` experiment in the target project as evidence.

## Answer

No. `sphinx-structured-toc` creates independent page-body link lists, while `sphinx-filtered-toctree` only filters native toctree entries. Sphinx discards child-document toctree captions when resolving the root global tree, so neither extension nor their composition provides contextual nested captions in the Canonical/Furo sidebar. A disposable dirhtml/LaTeX probe with the target’s installed versions confirmed this behavior. Additional HTML integration would be needed; an upstream change is not inherently required.

[Full findings and evidence](../research/02-existing-toctree-extensions.md)
