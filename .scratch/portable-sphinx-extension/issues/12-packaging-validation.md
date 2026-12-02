# 07: Packaging validation

**What to build:** Both sdist and wheel are built and inspected to confirm completeness. The wheel is installed into an isolated environment and a fixture runs against it. Byte-compilation and diff checks pass.

**Blocked by:** 04 (Test fixtures)

**Status:** ready-for-agent

- [x] sdist builds successfully
- [x] Wheel builds successfully
- [x] Both distributions include Python code, CSS, LICENSE, NOTICE, and README metadata
- [x] Wheel installs into an isolated environment
- [x] A fixture runs successfully against the isolated wheel installation
- [x] Byte-compilation passes
- [x] Formatting/linting passes (if configured)
- [x] `git diff --check` passes
- [ ] `git+https` installation tested only after the selected commit is public (deferred to ticket 11)
