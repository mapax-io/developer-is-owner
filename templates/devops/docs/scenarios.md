# Operational scenarios

What people do with the system. Each scenario keeps its number, UC-001, in checks, commits and history.

```mermaid
flowchart LR
  operator([Operator]) --> UC001[UC-001 Name]
```

## UC-001: <name>

- **Who needs it and why:**
- **Other people and systems:**
- **Covers:** REQ-xxx
- **Before it starts:**
- **Trigger:**
- **Must finish within:**
- **Strict order:** <no, or yes and what a wrong order would break; yes needs a sequence diagram>

**Main flow**
1. ...
2. ...

**Alternate flows**
- A1 (from step n): ...

**Error flows**
- E1 (at step n): <failure> -> <how it is noticed, and how it is recovered>

**Afterwards**
- Success: ...
- E1: ...
