# Security measures

Every measure names the check that proves it. `tools/dio_knowledge.py gaps` reports a measure without one. Cover at least: access, secrets, network, encryption, workload hardening, images and dependencies, audit logs, backups, patching.

## Diagram: Access and trust boundaries

Who and what can reach each part: people, pipelines and secrets. Each box is a zone; every arrow that crosses its edge crosses a trust boundary and needs a measure below.

```mermaid
---
title: Example, replace with "Access and trust boundaries (proposed, date)"
---
flowchart LR
  public([Anyone]) -->|HTTPS| edge
  operator([Operator]) -->|VPN and MFA| admin
  subgraph internet [Internet facing]
    edge[Gateway]
  end
  subgraph inside [Private zone]
    app[Application] --> db[(Database)]
    admin[Admin access] --> app
  end
  subgraph trusted [Delivery zone]
    pipeline[Pipeline]
  end
  secrets[Secret store]
  edge --> app
  pipeline -->|short-lived credentials| app
  app -->|own identity, read only| secrets
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Measures

**Hardening guide followed:** <the chosen platform's own guide and version>

| Measure | Protects against | Where (module) | REQ | Check |
| --- | --- | --- | --- | --- |
