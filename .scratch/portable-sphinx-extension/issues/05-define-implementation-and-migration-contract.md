# What implementation sequence and acceptance gates complete the extraction?

Type: grilling
Status: resolved
Blocked by: 01, 02, 03, 04

## Question

Using the resolved behavior, licensing, packaging, styling, and installation decisions, define the implementation-ready sequence and acceptance gates for the portable extension and the real documentation migration. Specify how to reconcile the two existing implementations without losing fail-closed behavior or divider markers; package/documentation/test layout; HTML, dirhtml, non-HTML, browser, and distribution checks; the CI support claims; removal of target-local duplication; and the explicit publish-and-pin workflow.

Keep implementation out of this planning ticket. The resulting specification must distinguish local validation from steps that commit, push, or update the target dependency, each of which requires an explicit user request. It must not claim Ulwazi browser validation before it runs or claim arbitrary theme support.

## Answer

Adopt the [implementation-ready specification](../spec.md). It defines the package/public API, strict-core/divider reconciliation, CSS loading and exact theme rules, GPL provenance, fixture/browser/non-HTML/distribution gates, CI support claims, documentation, target cleanup, and publish-and-pin sequence.

The implementation starts from this repository's strict fail-closed module and adds the target's group-end markers; it does not copy the target's simplified wrapper. The CSS opt-out suppresses both copying and linking the bundled asset while preserving structural behavior. Ulwazi divider browser checks are mandatory before being reported as validated.

Local target validation precedes any commit or push. Only after an explicitly requested extension push does the target pin the resulting full public commit and validate a clean `git+https` installation. No production implementation or repository migration was performed during planning.
