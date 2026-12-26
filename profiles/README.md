# Profiles

A profile says how DIO reads for a project type. Software and data/ML projects follow the [handbook's phases](../SDLC.md), and the profile says what each design artifact *is*; combine the two when a project mixes them. DevOps and infrastructure projects have [their own ten steps](devops.md) and their own prompt, with the same gates, numbering and history. A project with both [uses the two together](devops.md#software-and-infrastructure-in-one-project). The table shows how the three compare.

| DIO artifact | Software | DevOps / infrastructure | Data / ML |
| --- | --- | --- | --- |
| Actor | User, external system | Operator, developer, pipeline, cloud provider | Analyst, upstream source, consumer, scheduler |
| Use case | User-visible behaviour | Operational scenario (deploy, scale, roll back, rotate secret, restore) | Pipeline run, training run, report refresh |
| Data design | Tables, collections | Solution architecture: decisions, environments, network, state and secrets | Schemas, datasets, feature store, lineage |
| Sequence diagram | Calls between layers | System diagrams: cloud, platform, data, failover, access, monitoring, release pipeline; a sequence diagram only when the order is strict | Steps between sources, transforms, sinks, model registry |
| Class diagram | Interfaces, classes, methods and relations, extracted first from sequence participants and messages | Module design: modules, their inputs, outputs, operations, resources and dependencies | Pipeline stages, their inputs, outputs, parameters and dependencies, extracted first from sequence participants and messages |
| Infrastructure commits | Toolchain, dependencies, CI, environments, empty data stores | Only the foundation: state storage, credentials, pipeline, check tools; the modules themselves are scenario work | Orchestrator, storage, compute, experiment tracking, CI |
| Methods filled or changed | Class methods | Operations and resources of modules, pipeline jobs | Pipeline stages |
| Skeleton | Methods raising "not implemented" | Modules with inputs and outputs, no resources | Stages with signatures, no logic |
| Tests | Unit + use case tests | Static, policy, plan, integration and recovery checks | Schema tests, data quality tests, model evaluation thresholds |
| Release | Version tag, deploy | The same version promoted through the environments | Dataset or model version, promotion |

- [software.md](software.md)
- [devops.md](devops.md)
- [data-ml.md](data-ml.md)
