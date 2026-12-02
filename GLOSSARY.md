# Sphinx subdivided toctree

Domain language for grouping documents in Sphinx's left global navigation with native toctree captions.

## Language

**Navigation branch**:
A document's submenu in the left global navigation, including the document and all descendant documents reachable through its toctrees.
_Avoid_: filesystem branch, source directory, active branch

**Sidebar caption**:
A label for a group of documents within a navigation submenu, authored as a toctree caption and independent of in-page headings.
_Avoid_: MyST heading, section title, active-page caption

**Caption group**:
The sidebar caption and the consecutive navigation entries contributed by one native toctree.
_Avoid_: filesystem section, active-page group

**Portable extension**:
The installable Sphinx extension that supplies sidebar captions and their selected presentation independently of any one documentation project.
_Avoid_: target-local customization, documentation configuration
