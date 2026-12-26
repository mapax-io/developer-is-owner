# Module design

## Modules

| Module | Kind | Source | Justification (developer) |
| --- | --- | --- | --- |
| pipeline | Pipeline | Release pipeline diagram | not needed |
| network | Infrastructure module | Cloud and network diagram | not needed |
| cluster | Infrastructure module | ADR-001 | not needed |
| naming | Shared module | Other | One place for names and tags |

## Dependencies

| From module | Relation | To module | Source |
| --- | --- | --- | --- |
| pipeline | uses | network, cluster | UC-001 steps 2, 5 |
| cluster | depends on | network | UC-001 step 5 |
| network, cluster | depends on | naming | Justification of naming |

## Diagram: Module dependencies

```mermaid
---
title: Module dependencies (built, 2026-01-12)
---
flowchart LR
  pipeline --> network
```

## Diagram: Release pipeline

```mermaid
---
title: Release pipeline (built, 2026-01-12)
---
flowchart LR
  change[Change] --> build[Build] --> production[Production]
```

## Operations and resources

| Resource | Purpose | From |
| --- | --- | --- |
| pipeline.run(env) | Start | UC-001 step 1 |
| pipeline.rollback(env) | Go back to the last version | UC-002 step 1 |
| network.create(env) -> network_id | Network of one environment | UC-001 step 2 |
| network.subnet | Private subnet | network.create |
| cluster.create(env, network_id) | Cluster of one environment | UC-001 step 5 |
