# 07: Packaging validation

**What to build:** Both sdist and wheel are built and inspected to confirm completeness. The wheel is installed into an isolated environment and a fixture runs against it. Byte-compilation and diff checks pass.

**Blocked by:** 04 (Test fixtures)

**Status:** ready-for-agent

- [ ] sdist builds successfully
- [ ] Wheel builds successfully
- [ ] Both distributions include Python code, CSS, LICENSE, NOTICE, and README metadata
- [ ] Wheel installs into an isolated environment
- [ ] A fixture runs successfully against the isolated wheel installation
- [ ] Byte-compilation passes
- [ ] Formatting/linting passes (if configured)
- [ ] `git diff --check` passes
- [ ] `git+https` installation tested only after the selected commit is public (deferred to ticket 11)
