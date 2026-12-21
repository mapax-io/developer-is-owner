## #<N> [<UC IDs / CR / BUG>] <summary>

**History entry:** U-<n>
**Gate requested:** G<n>

### Use cases served
- UC-xxx: <name>

### Checklist (Developer is Owner)
- [ ] Commit message is `#<N> [IDs] summary`, N = highest on main + 1
- [ ] New entry at the top of docs/HISTORY.md naming this commit number
- [ ] Docs match the implementation (use cases, sequence, class diagram, data design, traceability)
- [ ] Tests were written first and seen failing; no test was changed to make it pass
- [ ] All tests pass
- [ ] No open critical/high finding from SAST, dependency, image or secret scans (or recorded in risk-register.md)
- [ ] Any change to approved design has an approved CR
