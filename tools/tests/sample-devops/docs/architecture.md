# Solution architecture

## Diagram: Cloud and network

```mermaid
---
title: Cloud and network (built, 2026-01-12)
---
flowchart LR
  users([Users]) -->|HTTPS| cluster[Cluster]
```

## Diagram: Platform

```mermaid
---
title: Platform (built, 2026-01-12)
---
flowchart LR
  gateway[Gateway] --> web[Web]
```

## Diagram: Data and backups

**Not needed:** Dana agreed on 2026-01-10 that this environment keeps no data

## Diagram: Failover and recovery

![Failover and recovery (proposed, 2026-01-10)](failover.svg)

## Environments

| Environment | Purpose |
| --- | --- |
| production | Client use |
