# Update history

Newest first. Each update has a new U number and names its commit number. Format:

```markdown
## U-<n> · <YYYY-MM-DD> · Commit #<N>

**Use cases:** <UC IDs, DESIGN or INFRA> · **Also:** <CR/BUG/INC IDs or none> · **Gate:** <G1..G7 approved by <developer>, or none>

**Why:** <one or two sentences>

**Changed**
- Docs: <files and sections>
- Infrastructure: <what was set up, and the REQ or data design entry it comes from>
- Classes and methods: <filled: ...; changed: ..., with signatures>
- Data: <migrations>
- Tests: <added or changed; now passing; suite failing count before and after>
```

---

## U-001 · YYYY-MM-DD · Commit #1

**Use cases:** DESIGN · **Also:** none · **Gate:** none

**Why:** Adopt the Developer is Owner lifecycle for this project.

**Changed**
- Docs: created docs/ from the DIO templates.
