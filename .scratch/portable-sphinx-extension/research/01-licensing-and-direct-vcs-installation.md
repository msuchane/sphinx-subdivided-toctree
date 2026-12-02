# Can the portable extension use Apache 2.0 and install directly from GitHub?

Date: 2026-12-02  
Ticket: [`01-select-license-and-installation-route.md`](../issues/01-select-license-and-installation-route.md)

> Historical research note: this report initially evaluated Apache 2.0 as the preference. The user subsequently clarified the implementation's provenance and explicitly selected **GPL-3.0-only**. The resolved ticket and implementation specification supersede the Apache recommendation below.

## Conclusion

**Apache 2.0 is a reasonable software-license preference and fits the inspected Sphinx dependency environment, but that does not make it a permissible outbound license for CC BY-SA 4.0-covered code.** Use it for the extracted implementation only after confirming that every relevant copyright owner has authorized that grant (for example, through ownership or explicit dual licensing). If the extracted files remain solely CC BY-SA 4.0-covered, do not assume that they can be redistributed under Apache 2.0.

**Direct installation from the public GitHub repository is supported through pip's VCS requirements and the documentation repository's existing Read the Docs configuration.** No PyPI release or vendoring is required. The pinned commit must first contain usable Python packaging metadata; the currently public commit does not.

This is practical planning information, not a legal opinion about copyright ownership, derivative-work status, or a particular distribution.

## 1. Dependency compatibility and extraction permission are different questions

### The Python/Sphinx environment does not present a dependency-license blocker

The directly imported runtime dependencies in `docs/_ext/submenu_captions.py` are Sphinx and Beautiful Soup. The inspected implementation does not import `canonical_sphinx` or `ulwazi`; those are loaded by the test fixtures and target environment. Relevant inspected licenses are:

| Component | Inspected version | License evidence | Practical consequence |
| --- | --- | --- | --- |
| Python | PSF License Version 2 | Python's official history and license page grants broad use, modification, and distribution rights and describes current Python as GPL-compatible.[^python-license] | No Python-imposed outbound license for an independent extension. |
| Sphinx | 7.4.7 | Two-clause BSD, apart from separately identified incorporated software.[^sphinx-license] | Permissive dependency; no same-license requirement for this extension. |
| Beautiful Soup | 4.15.0 | MIT license in the installed distribution.[^bs4-package] | Permissive dependency; no same-license requirement for this extension. |
| Furo | 2025.12.19 | MIT license.[^furo-license] | Permissive theme dependency. |
| MyST Parser | 4.0.1 | MIT classifier and license file in the installed distribution.[^environment] | Permissive documentation dependency. |
| `canonical-sphinx` | 0.7.1 | The installed license and upstream repository contain **LGPLv3**, despite the broad “GNU General Public License (GPL)” classifier.[^canonical-license] | LGPLv3 section 4 expressly permits combined works under terms of the distributor's choice, subject to its conditions. It does not require this separate module to be LGPL. |
| Ulwazi | 1.0.3 | Distribution metadata declares **GPL-3.0-only** and ships the GPLv3 text.[^ulwazi-package] | Apache 2.0 is GPLv3-compatible, but a GPL-covered combined/derivative distribution would need GPLv3 treatment. Merely testing the separate extension with the theme is not evidence that the extension itself must be GPL. |

Both the Apache Software Foundation and the Free Software Foundation describe Apache 2.0 as compatible with **GPL version 3**, not GPL version 2. The ASF states that Apache 2.0 code can be included in GPLv3 projects, while GPLv3 code cannot be included under an Apache-project outbound license; this is one-way compatibility.[^apache-gpl][^fsf-apache] FSF guidance also distinguishes licensing an independent module from the license applicable to a combined program.[^fsf-modules]

Therefore, no inspected dependency gives a reason to reject Apache 2.0 for the separately distributed extension. That conclusion would need reassessment if theme/library code were copied into it or it were distributed as part of a GPL-covered combined work. It says nothing about permission to relicense code obtained under CC BY-SA.

### CC BY-SA controls the outbound options for covered, adapted material

The source repository's root `LICENSE` is CC BY-SA 4.0 at inspected commit `08c713515d3eb784f555b939bd541737cc1e330b`. No contrary per-file license notice was found in the inspected implementation, test module, or caption-specific CSS. Planning should therefore treat those extracted materials as BY-SA-covered unless the responsible rightsholder establishes otherwise.[^source-tree]

Section 3(b) of BY-SA 4.0 requires the Adapter's License for shared Adapted Material to be a Creative Commons license with the same elements (version 4.0 or later) or a CC-designated BY-SA Compatible License.[^cc-legalcode] CC's definitive compatibility page lists Free Art License 1.3 and **GPLv3**, the latter one-way only. **Apache 2.0 is not listed as a BY-SA 4.0-compatible outbound license.**[^cc-compatible]

Consequently, Apache 2.0 must not be inferred from permissive Python/Sphinx dependencies, from Apache 2.0's GPLv3 compatibility, or from the fact that the artifact is software. Whether a larger assembly is Adapted Material or a collection can be fact-specific; CC says a collection may have its own license without changing the license of the included work. That distinction is not a safe basis for re-labeling these copied and modified implementation files: the extraction and adaptation itself is the issue that needs permission or a compliant license path.[^cc-faq]

### Ownership or additional permission can change the answer

CC explains that the rights holder is often, but not always, the creator, and tells reusers to contact the rights holder for permissions beyond the public license. CC licenses are non-exclusive, so a rights holder can offer the same material under another license as well (dual/multi-licensing). An additional Apache 2.0 grant would not revoke existing recipients' BY-SA rights.[^cc-permission][^cc-dual]

The inspected Git history is useful provenance but not proof of authority:

- `docs/_ext/submenu_captions.py` has three commits, all authored by Marek Suchánek: `65b3a2f6b5c88773cf4f7e49d577cb07c1a85ed3`, `73230e248ee457d040fa921f4d4d173d334815bb`, and `08c713515d3eb784f555b939bd541737cc1e330b`.
- `tests/test_submenu_captions.py` has two inspected commits, both authored by Marek: `65b3a2f6b5c88773cf4f7e49d577cb07c1a85ed3` and `50fdae3437e69ff4429c388613d89005f775a6f9`.
- Every line in the caption-specific CSS block at `docs/_static/css/custom.css:171-196` is attributed to Marek in `git blame`; those changes came from commits `75114042b894a9e07ad3f3e5ea616a9219e017e9` and `08c713515d3eb784f555b939bd541737cc1e330b`.

This evidence does not establish who owns copyright, especially for work created in employment, and it does not by itself cover every copied fixture or later extension-repository change. Confirm the owner(s) and authorization under the applicable employer/open-source policy rather than relying on Git authorship alone.[^source-history]

### CC supports the preference for a software license, not an Apache relicensing shortcut

CC recommends against applying its licenses to software and instead recommends licenses recognized as free by the FSF and open source by OSI, citing source-code, patent, and interoperability considerations. The same FAQ notes BY-SA 4.0's special one-way compatibility with GPLv3.[^cc-software] Apache 2.0 is an OSI-approved, FSF-recognized free software license and is GPLv3-compatible.[^osi-apache][^fsf-apache]

Thus, preferring Apache 2.0 for a new, independently owned extension aligns with CC's general software guidance. It does **not** waive ShareAlike on code already received under BY-SA, and it does not make Apache 2.0 one of CC's approved adapter licenses. GPLv3 is a separate possible compatibility route with its own conditions, not evidence for Apache 2.0 compatibility; it should be selected only after deliberate review rather than treated as a default workaround.

## 2. Recommended licensing answer

1. **Prefer Apache 2.0 for the portable extension only after a recorded ownership/authorization check.** If all relevant rightsholders authorize it, the Sphinx ecosystem is compatible and an additional/dual Apache 2.0 grant is consistent with CC's non-exclusive model.
2. **If authorization is unavailable or uncertain, do not publish an Apache-2.0 `LICENSE` or metadata for the extracted work yet.** Retain BY-SA 4.0 for the copied/adapted material with appropriate attribution, source links, license notices, and modification notices, or obtain specific review of another permitted route. The exact treatment of independent additions and larger combinations should be reviewed on the actual distribution.
3. Record that check as a blocking human decision, not as a dependency-compatibility assumption. See the linked decision ticket. **Update:** the user subsequently selected GPL-3.0-only and clarified that the code originated as an integral part of this extension effort, so no Apache authorization checkpoint remains in the plan.

## 3. Direct HTTPS VCS installation with pip and Read the Docs

Pip supports `ProjectName @ VCS_URL` direct requirements, including `git+https`, and permits a branch, tag, or commit hash after `@`. Pip prefers a full commit hash and builds non-editable VCS projects locally before installation.[^pip-vcs] Requirements files accept requirement specifiers and VCS project URLs.[^pip-requirements]

Read the Docs uses pip by default for `python.install` and accepts a requirements-file path.[^rtd-config] The documentation repository already has:

```yaml
python:
  install:
  - requirements: docs/requirements.txt
```

Therefore, after packaging metadata exists in the pinned public commit, add this exact requirement to `docs/requirements.txt`:

```text
sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@<FULL_40_HEX_COMMIT_SHA>
```

A concrete full-commit example using the currently public `main` commit is:

```text
sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@0703eb06bcbeb2a2069dd845a0b1c21e575c01fe
```

**Do not use the concrete example as an installation instruction today.** HTTPS `git ls-remote` confirmed public commit `0703eb06bcbeb2a2069dd845a0b1c21e575c01fe`, and that revision has no `pyproject.toml`, `setup.py`, or `setup.cfg`. Replace it with the full hash of a later commit containing the package metadata and intended license. The distribution name in the requirement should match that metadata's `project.name`.[^extension-tree][^pypa-packaging]

No `.readthedocs.yaml` change is needed for this mechanism. Read the Docs separately recommends pinning dependencies for reproducibility; a full VCS commit pins this extension but does not pin its transitive dependencies.[^rtd-reproducible]

## 4. Decision caveat to carry forward

**Historical recommendation:** block an Apache-2.0 license/packaging declaration on human confirmation of the rightsholder(s) and permission for all extracted code, CSS, tests, and relevant fixtures. Dependency compatibility is not authorization. Git authorship is not proof of copyright ownership. **Resolution:** the user selected GPL-3.0-only and clarified the code's origin in this extension effort; follow the resolved license ticket and preserve the applicable provenance and notices.

## Sources

[^python-license]: Python Software Foundation, [History and License](https://docs.python.org/3/license.html), especially “Terms and conditions” and PSF License Version 2.

[^sphinx-license]: Sphinx 7.4.7, [`LICENSE.rst`](https://github.com/sphinx-doc/sphinx/blob/v7.4.7/LICENSE.rst); installed license checked directly.

[^bs4-package]: Installed `beautifulsoup4-4.15.0.dist-info/licenses/LICENSE`; [PyPI 4.15.0 metadata](https://pypi.org/pypi/beautifulsoup4/4.15.0/json).

[^furo-license]: Furo 2025.12.19, [`LICENSE`](https://github.com/pradyunsg/furo/blob/2025.12.19/LICENSE); installed license checked directly.

[^environment]: Read-only inspection of both repositories' installed package metadata and license files. The target `.readthedocs.yaml` selects Python 3.11; local virtual environments contain Python 3.14.4. These local versions are evidence for the inspected environment, not a required extension support matrix.

[^canonical-license]: `canonical-sphinx` 0.7.1 installed `LICENSE` and `METADATA`; upstream [`LICENSE`](https://github.com/canonical/canonical-sphinx/blob/main/LICENSE); [PyPI 0.7.1 metadata](https://pypi.org/pypi/canonical-sphinx/0.7.1/json); GNU [LGPLv3 section 4](https://www.gnu.org/licenses/lgpl-3.0.html).

[^ulwazi-package]: Ulwazi 1.0.3 installed `METADATA` and `licenses/LICENSE`; [PyPI 1.0.3 metadata](https://pypi.org/pypi/ulwazi/1.0.3/json), which declares `GPL-3.0-only` and links the [upstream repository](https://github.com/canonical/ulwazi).

[^apache-gpl]: Apache Software Foundation, [Apache License v2.0 and GPL Compatibility](https://www.apache.org/licenses/GPL-compatibility.html).

[^fsf-apache]: Free Software Foundation, [Various Licenses and Comments about Them — Apache License, Version 2.0](https://www.gnu.org/licenses/license-list.html#apache2).

[^fsf-modules]: Free Software Foundation, [GNU licenses FAQ — module and plug-in licensing](https://www.gnu.org/licenses/gpl-faq.html#GPLModuleLicense) and [plug-ins](https://www.gnu.org/licenses/gpl-faq.html#GPLAndPlugins). These are general FSF interpretations, not a determination about this extension.

[^source-tree]: Read-only inspection of `/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation` at `08c713515d3eb784f555b939bd541737cc1e330b`: root `LICENSE`, `docs/_ext/submenu_captions.py`, `docs/_static/css/custom.css`, `tests/test_submenu_captions.py`, `docs/requirements.txt`, and `.readthedocs.yaml`.

[^cc-legalcode]: Creative Commons, [CC BY-SA 4.0 Legal Code](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en), sections 1, 2(a), 3(a), and 3(b).

[^cc-compatible]: Creative Commons, [Compatible Licenses — BY-SA 4.0](https://creativecommons.org/compatiblelicenses), and [CC BY-SA 4.0 now one-way compatible with GPLv3](https://creativecommons.org/2015/10/08/cc-by-sa-4-0-now-one-way-compatible-with-gplv3/).

[^cc-faq]: Creative Commons FAQ, [When is my use considered an adaptation?](https://creativecommons.org/faq/#when-is-my-use-considered-an-adaptation) and [If I create a collection that includes a work offered under a CC license, which license(s) may I choose for the collection?](https://creativecommons.org/faq/#if-i-create-a-collection-that-includes-a-work-offered-under-a-cc-license-which-licenses-may-i-choose-for-the-collection).

[^cc-permission]: Creative Commons FAQ, [Who gives permission to use material offered under Creative Commons licenses?](https://creativecommons.org/faq/#who-gives-permission-to-use-material-offered-under-creative-commons-licenses).

[^cc-dual]: Creative Commons FAQ, [How do CC licenses operate?](https://creativecommons.org/faq/#how-do-cc-licenses-operate) and [Can I enter into separate or supplemental agreements with users of my work?](https://creativecommons.org/faq/#can-i-enter-into-separate-or-supplemental-agreements-with-users-of-my-work).

[^source-history]: Read-only `git log` and `git blame` evidence for the paths listed in [^source-tree]. No ownership or permission inference is made from author metadata alone.

[^cc-software]: Creative Commons FAQ, [Can I apply a Creative Commons license to software?](https://creativecommons.org/faq/#can-i-apply-a-cc-license-to-software).

[^osi-apache]: Open Source Initiative, [Apache License, Version 2.0](https://opensource.org/license/apache-2-0); Apache Software Foundation, [license text and application appendix](https://www.apache.org/licenses/LICENSE-2.0).

[^pip-vcs]: pip, [VCS Support](https://pip.pypa.io/en/stable/topics/vcs-support/), including direct URL form, `git+https`, commit revisions, full-hash preference, and non-editable builds.

[^pip-requirements]: pip, [Requirements File Format](https://pip.pypa.io/en/stable/reference/requirements-file-format/).

[^rtd-config]: Read the Docs, [Configuration file reference — `python.install` and requirements files](https://docs.readthedocs.io/en/stable/config-file/v2.html#python-install).

[^extension-tree]: Extension repository at `0703eb06bcbeb2a2069dd845a0b1c21e575c01fe`, confirmed through public [GitHub repository](https://github.com/msuchane/sphinx-subdivided-toctree) and HTTPS `git ls-remote`; no license or packaging metadata present.

[^pypa-packaging]: Python Packaging Authority, [Packaging Python Projects — package files and `pyproject.toml`](https://packaging.python.org/en/latest/tutorials/packaging-projects/#creating-the-package-files).

[^rtd-reproducible]: Read the Docs, [How to create reproducible builds](https://docs.readthedocs.io/en/stable/guides/reproducible-builds.html).
