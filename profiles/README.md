# Profiles

DIO's pipeline is the same for every project type. A profile says what each design artifact *is* for that type. Pick one, or combine them when a project mixes types (for example an app with its own infrastructure).

| DIO artifact | Software | DevOps / infrastructure | Data / ML |
| --- | --- | --- | --- |
| Actor | User, external system | Operator, developer, CI system, cloud provider | Analyst, upstream source, consumer, scheduler |
| Use case | User-visible behaviour | Operational scenario (deploy, scale, roll back, rotate secret, restore) | Pipeline run, training run, report refresh |
| Data design | Tables, collections | State, inventories, config and secret layout | Schemas, datasets, feature store, lineage |
| Sequence diagram | Calls between layers | Steps between CI, IaC tool, cluster, cloud APIs | Steps between sources, transforms, sinks, model registry |
| Class diagram | Interfaces, classes, methods and relations, extracted first from sequence participants and messages | Modules (Terraform/Helm/Ansible), their inputs, outputs, resources and dependencies, extracted first from sequence participants and messages | Pipeline stages, their inputs, outputs, parameters and dependencies, extracted first from sequence participants and messages |
| Infrastructure commits | Toolchain, dependencies, CI, environments, empty data stores | Only the foundation: state backend, provider and credential wiring, CI runner; the modules themselves are use case work | Orchestrator, storage, compute, experiment tracking, CI |
| Methods filled or changed | Class methods | Modules and their resources, pipeline jobs | Pipeline stages |
| Skeleton | Methods raising "not implemented" | Modules with variables and outputs, no resources | Stages with signatures, no logic |
| Tests | Unit + use case tests | Static checks, policy tests, plan tests, integration tests | Schema tests, data quality tests, model evaluation thresholds |
| Release | Version tag, deploy | Environment promotion | Dataset or model version, promotion |

- [software.md](software.md)
- [devops.md](devops.md)
- [data-ml.md](data-ml.md)
