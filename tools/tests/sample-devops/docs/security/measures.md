# Security measures

## Diagram: Access and trust boundaries

```mermaid
---
title: Access and trust boundaries (built, 2026-01-12)
---
flowchart LR
  pipeline[Pipeline] --> cluster[Cluster]
```

| Measure | Protects against | Where (module) | REQ | Check |
| --- | --- | --- | --- | --- |
| Private subnet only | Data theft | network | REQ-003 | test_create__no_public_address |
