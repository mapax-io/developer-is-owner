# Profile: DevOps and infrastructure

Use for infrastructure as code, platform work, CI/CD pipelines, Kubernetes, and operations runbooks.

## Artifacts

- **Requirements:** availability targets (SLOs), recovery objectives (RPO/RTO), cost limits, compliance needs, environments.
- **Use cases:** operational scenarios, each with error flows. Examples: UC-001 Provision staging environment, UC-002 Deploy a service version, UC-003 Roll back a failed deploy, UC-004 Rotate a database secret, UC-005 Restore from backup, UC-006 Scale under load.
- **Data design:** what state exists and where (IaC state backends, secret stores, config maps, DNS records, inventories), who may read or change it, its classification.
- **Sequence diagrams:** participants are the operator, CI runner, IaC tool, cluster, cloud APIs, secret store, monitoring. Error flows show what happens when a step fails and how it is recovered.
- **Class extraction → module extraction:** each participant this project configures (cluster, secret store, monitoring, CI runner) becomes a module; the operator and the cloud APIs do not. A value passed from one participant to another gives a dependency between their modules. Modules no sequence shows (shared networking, naming, tagging) need the developer's justification.
- **Class diagram → module diagram:** each Terraform module, Helm chart, Ansible role or pipeline job as a box, with its inputs (variables), outputs and the resources it owns; dependencies between modules as arrows. Every input and output traces to a sequence step.

## Infrastructure commits

Here infrastructure is also the product, so `[INFRA]` covers only the foundation the modules need: repository layout, state backend, provider and credential wiring, CI runner, policy and test tools. Every module in the module diagram is use case work. `Fills:` and `Changes:` then list modules and their resources, such as `network.subnet`, or pipeline jobs.

## Skeleton

Modules with their `variables`, `outputs` and empty resource blocks (or charts with `values.yaml` and empty templates; pipeline jobs that only `exit 1` with "not implemented").

## Tests

| Level | Tool examples |
| --- | --- |
| Static | `terraform validate`, tflint, hadolint, kubeconform, actionlint, shellcheck |
| Policy | Checkov, OPA/Conftest, Kyverno (encryption on, no public buckets, resource limits set) |
| Plan | assert on `terraform plan` JSON: expected resources created, nothing destroyed |
| Integration | Terratest, kind/k3d clusters, smoke tests after deploy |
| Recovery | a scripted restore and rollback per release (control 12) |

Tag each test with its use case in its name or path (`tests/UC-003_rollback/`).

## Project knowledge

`tools/dio_knowledge.py` reads the same tables for every project type. Modules take the place of classes and their resources or jobs the place of methods, such as `network.subnet`. Tests named by path, such as `tests/UC-003_rollback/`, are linked to their use case but not to a module.

## Release

Environment promotion (dev → staging → production) is the release; G7 covers production promotion. Each promotion is an update with a history entry naming the version and environment.
