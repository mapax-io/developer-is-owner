## #<N> [<DESIGN, INFRA, or UC IDs / CR / BUG>] <summary>

**History entry:** U-<n>
**Gate requested:** G<n>

### Use case served (several only for a CR, BUG, INC or release)
- UC-xxx: <name>

### Methods and tests
<!-- Keep the three lines in this form; they go into the squash commit. Delete them only for DESIGN and INFRA. -->
Fills: <Interface.method, ... or none>
Changes: <Interface.method, ... or none>
Passes: <test names, all, or none>

### Checklist (Developer is Owner)
- [ ] Commit message is `#<N> [IDs] summary`, N = highest on main + 1
- [ ] Commit order followed: design, infrastructure, skeleton, tests, then use cases
- [ ] If it names a use case, the commit body has the same `Fills:`, `Changes:` and `Passes:` lines
- [ ] New entry at the top of docs/HISTORY.md naming this commit number
- [ ] Docs match the implementation (use cases, sequence, class diagram, data design, traceability)
- [ ] `python tools/dio_knowledge.py gaps` shows no new gap, or each one is named here
- [ ] Tests were written first and seen failing; no test was changed to make it pass
- [ ] All tests pass
- [ ] DevOps only: the plan is in this description without secrets, the developer agreed to it before it was applied, and it destroys nothing unnamed; diagrams show what is now built
- [ ] No open critical/high finding from SAST, dependency, image or secret scans (or recorded in risk-register.md)
- [ ] Any change to approved design, a signature after G4 or a test after G5 has an approved CR
