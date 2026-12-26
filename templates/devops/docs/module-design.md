# Module design

Take the modules from the drawings in `architecture.md`, `security/measures.md` and `monitoring.md`, from the decisions, and from any sequence diagram. Every row names its source.

## Modules

A module is one Terraform or OpenTofu module, Helm chart, Ansible role, Compose project or pipeline. Its source is a diagram, a decision (ADR-xxx), a scenario (UC-xxx), a security measure or monitoring. A module with another source needs a justification from the developer: a short text saying why it is needed.

| Module | Kind | Source | Justification (developer) |
| --- | --- | --- | --- |
| pipeline | Pipeline | Release pipeline diagram | not needed |
| network | Infrastructure module | Cloud and network diagram | not needed |
| cluster | Infrastructure module | Platform diagram, ADR-000 | not needed |
| naming | Shared module | Other | <example: one place for names and tags> |

Not modules: people, cloud APIs and other outside systems.

## Dependencies

| From module | Relation | To module | Source |
| --- | --- | --- | --- |
| pipeline | uses | network, cluster | UC-000 step 2 |
| cluster | depends on | network | Cloud and network diagram (network_id) |
| network, cluster | depends on | naming | Justification of naming |

## Diagram: Module dependencies

Which module needs which, from the table above.

```mermaid
---
title: Example, replace with "Module dependencies (proposed, date)"
---
flowchart LR
  pipeline --> network
  pipeline --> cluster
  cluster -->|network_id| network
  network --> naming
  cluster --> naming
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Diagram: Release pipeline

How a change reaches production: repository, build, scans, environments, who approves, and the way back.

```mermaid
---
title: Example, replace with "Release pipeline (proposed, date)"
---
flowchart TB
  repo[Reviewed change on main] --> build[Build once] --> scan{Scans and checks pass?}
  scan -->|no| author([Author])
  scan -->|yes| staging[Deploy to staging] --> smoke{Checks pass?}
  smoke -->|no| author
  smoke -->|yes| go{Developer approves}
  go --> prod[Deploy the same version to production] --> watch{Targets still met?}
  watch -->|no| rollback[Roll back to the last version]
```

**Not needed:** <reason the developer agreed to, if this project has no such part; then delete the drawing. Otherwise delete this line>

## Inputs and outputs

| Module name | Inputs | Outputs | Differs per environment |
| --- | --- | --- | --- |
| network | env, cidr | network_id | cidr |

## Operations and resources

Written as `module.name`. An operation comes from a step of a scenario, or of its sequence diagram when it has one; a resource names the operation or diagram it comes from.

| Resource | Purpose | From |
| --- | --- | --- |
| pipeline.run(env) | Start the scenario | UC-000 step 1 |
| network.create(env) -> network_id | Network of one environment | UC-000 step 2 |
| network.subnet | Private subnet for the cluster | network.create |
| cluster.create(env, network_id) | Cluster of one environment | UC-000 step 2 |
