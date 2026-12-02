# Which license and installation route should the extracted extension use?

Type: grilling
Status: resolved
Blocked by:

## Question

Choose the portable package's license and the mechanism by which `unified-ubuntu-documentation` consumes it before a PyPI release. Account for the implementation's provenance, the Sphinx/theme dependency environment, Read the Docs, reproducibility, and the user's preference for a software license.

## Answer

Use **GPL-3.0-only** for the extension. The user explicitly selected this route after reviewing Apache 2.0 and CC BY-SA 4.0 considerations. The user considers the extracted code integral to and originating in this extension effort; placement in `unified-ubuntu-documentation` was solely to provide a testing site. Preserve the documented provenance and satisfy GPLv3 and applicable BY-SA attribution/source/modification-notice requirements rather than treating the license choice as erasing history.

Creative Commons designates GPLv3 as a one-way BY-SA 4.0 adapter-license option. Use `GPL-3.0-only`, not an assumed `GPL-3.0-or-later` designation. Matching Ulwazi's license is beneficial but is not the basis for the decision.

Install directly from the user's public GitHub repository through pip's HTTPS VCS support. After package metadata is committed and pushed to `main`, add this form to `docs/requirements.txt`:

```text
sphinx-subdivided-toctree @ git+https://github.com/msuchane/sphinx-subdivided-toctree.git@<FULL_40_HEX_COMMIT_SHA>
```

Read the Docs already installs that requirements file with pip, so no new installation mechanism is needed. Pin a full commit containing the selected license and packaging metadata; update the hash deliberately to upgrade. Do not use the current public commit, which is not installable.

Evidence: [licensing and direct VCS research](../research/01-licensing-and-direct-vcs-installation.md), followed by the user's explicit GPL selection and provenance clarification.
