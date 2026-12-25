# Module design

Take the modules and dependencies from `sequence/` first, then draw them. Every row names its source: a sequence diagram, a decision, a security measure, monitoring, or any other reason.

## Modules

A module is one Terraform or OpenTofu module, Helm chart, Ansible role, Compose project or pipeline. A module that no sequence diagram shows needs a justification from the developer: a short text saying why it is needed.

| Module | Kind | Source | Justification (developer) |
| --- | --- | --- | --- |
| pipeline | Pipeline | UC-000 participant pipeline | not needed |
| network | Infrastructure module | UC-000 participant network | not needed |
| cluster | Infrastructure module | UC-000 participant cluster | not needed |
| naming | Shared module | Other | <example: one place for names and tags> |

Not modules: Operator, CloudAPI (outside the project).

## Dependencies

| From module | Relation | To module | Source |
| --- | --- | --- | --- |
| pipeline | uses | network, cluster | UC-000 steps 2, 5 |
| cluster | depends on | network | UC-000 step 5 (network_id) |
| network, cluster | depends on | naming | Justification of naming |

## Diagram

```mermaid
flowchart LR
  pipeline --> network
  pipeline --> cluster
  cluster -. network_id .-> network
  network -.-> naming
  cluster -.-> naming
```

## Inputs and outputs

| Module name | Inputs | Outputs | Differs per environment |
| --- | --- | --- | --- |
| network | env, cidr | network_id | cidr |

## Operations and resources

Written as `module.name`. An operation comes from a sequence step; a resource it creates names that operation.

| Resource | Purpose | From |
| --- | --- | --- |
| pipeline.run(env) | Start the scenario | UC-000 step 1 |
| network.create(env) -> network_id | Network of one environment | UC-000 step 2 |
| network.subnet | Private subnet for the cluster | network.create |
| cluster.create(env, network_id) | Cluster of one environment | UC-000 step 5 |
