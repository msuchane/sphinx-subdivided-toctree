# 03: Fail closed on mismatched or ambiguous navigation branches

**What to build:** Safe, diagnosable behavior for navigation structures the integration cannot align with their source toctrees. Unsupported transformed entries and multiply included captioned indices remain completely unchanged and emit actionable warnings instead of receiving guessed or partial captions.

**Blocked by:** 02 — Support complete static caption groups across navigation branches

**Status:** ready-for-agent

- [ ] Separate negative fixtures cover a conditionally filtered or otherwise mismatched toctree and a multiply included captioned index, independently from the positive warning-free fixture.
- [ ] Source groups and original direct submenu items are compared positionally across the complete flattened sequence, including uncaptioned groups, internal entries with custom titles, and external entries; descendant items do not participate in their ancestor's alignment.
- [ ] A missing submenu, a missing direct list despite nonempty source entries, unequal lengths, or any entry mismatch leaves the entire affected submenu unchanged and emits an actionable warning identifying the document and mismatch reason.
- [ ] Multiple navigation items representing the same captioned source document leave every occurrence unchanged and emit the specified document-specific ambiguity warning.
- [ ] Failure paths insert no partial group captions, guess no caption boundaries, and add, remove, move, or duplicate no entries.
- [ ] Negative tests assert the expected warnings and unchanged navigation for both HTML and dirhtml, while the positive fixture continues to pass with warnings treated as errors.
