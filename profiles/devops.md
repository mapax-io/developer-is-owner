# Profile: DevOps and infrastructure

Use for infrastructure as code, platform work, CI/CD pipelines, Kubernetes or Docker environments, monitoring, and operations.

A DevOps project does not follow the software phases. It has its own ten steps, with the same seven gates approved by the developer, the same commit and history rules, and the same tools. The full steps are in the [DevOps playbook](../spec/devops-steps.md), and the assistant's instructions in the [DevOps prompt](../templates/project-instructions-devops.md).

## The ten steps

| Step | Question it answers | Document | Gate |
| --- | --- | --- | --- |
| 1. Discovery | What do we have today, and what limits us? | discovery.md | |
| 2. Requirements | What must it achieve, in numbers? | requirements.md | G1 |
| 3. Operational scenarios | What must people be able to do with it? | scenarios.md | G2 |
| 4. Solution architecture | Which platform, hosting and environments? | decisions.md, architecture.md | G3 |
| 5. Security design | What can go wrong, and what stops it? | security/measures.md | |
| 6. Monitoring and reporting design | How do we know it works, and who sees what? | monitoring.md | |
| 7. Detailed design | Which modules, and how does a change reach production? | module-design.md, sequence/ when the order is strict | G4, design freeze |
| 8. Foundation and failing checks | Is everything ready to build against? | | G5 |
| 9. Implement by scenario | Does this scenario work? | runbooks.md | G6, each scenario |
| 10. Readiness and production | Is it safe to go live? | releases.md, evidence/ | G7 |

After G7 the project is in operation: reports, drift checks, restore tests and access reviews go in the operation log in `runbooks.md`; incidents come back as bugs or change requests.

## How the handbook's words read here

| Handbook | DevOps |
| --- | --- |
| User stories and use cases | Operational scenarios, numbered UC-001 |
| Data design | Solution architecture: environments, network, state and secrets |
| Class diagram | Module design |
| Entity diagram | None; the system diagrams below |
| Sequence diagram for every use case | Only for a scenario whose steps must run in a strict order |
| Method | Operation or resource, written `module.name`, such as `network.subnet` |
| Skeleton | Modules with inputs and outputs and no resources; pipeline jobs that exit with "not implemented" |
| Tests | Checks |

## Diagrams

Infrastructure is understood from pictures of the system, not from classes or calls. The templates hold a starter for each one, next to the tables it belongs to.

| Diagram | Question it answers | Step and document |
| --- | --- | --- |
| Current system | What runs today? | 1, discovery.md |
| Cloud and network | Where does everything run, and how does traffic reach it? | 4, architecture.md |
| Platform | What runs on which cluster, server or container host? | 4, architecture.md |
| Data and backups | Where is the data, and how is it copied? | 4, architecture.md |
| Failover and recovery | What happens when the main part fails, in which order, and who decides? | 4, architecture.md |
| Access and trust boundaries | Who and what can reach each part? | 5, security/measures.md |
| Monitoring and alerts | How is a problem noticed, and who is told? | 6, monitoring.md |
| Release pipeline | How does a change reach production, and how does it go back? | 7, module-design.md |
| Module dependencies | Which module needs which? | 7, module-design.md |

- **Draw what the project has.** A small project may need three of these. The others are marked "Not needed" with a reason the developer agreed to, so that nothing is forgotten by accident.
- **Every title says what it is:** `Platform (proposed, 2026-01-31)`, `Platform (built, v1.0.0)` or `Current system (today, 2026-01-10)`. A plan is then never mistaken for what is running.
- **The developer approves them** at G3 (architecture) and G4 (the rest). After that, a commit that changes the infrastructure updates its diagram too.
- **Sequence diagrams are the exception.** Draw one when several parts must act in a strict order and a wrong order causes harm: switching to a second site, restoring a database, replacing a secret, moving data. For other scenarios the numbered steps are enough.
- **No class or entity diagrams** for infrastructure, and no secret or real address in any drawing.

The set follows the [C4 model](https://c4model.com/diagrams/deployment), which describes a running system with deployment diagrams and uses dynamic diagrams sparingly, and OWASP's [threat modelling advice](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) to show trust boundaries and data flows.

## Choosing the platform

Start from the simplest platform that meets the requirements, and move up only for a stated reason. The developer chooses; the decision and its reason are recorded.

| Platform | Fits when | Main cost |
| --- | --- | --- |
| Local machine | Development, demos and trying things out | Never production |
| Docker Compose on a server | A few services, steady traffic, short downtime is acceptable | One server is a single point of failure |
| Managed containers or serverless | A small team that does not want to run servers | Tied to a provider |
| Managed Kubernetes | Many services that scale separately, frequent releases without downtime, someone who knows it well | More to learn, secure and pay for |
| Self-hosted Kubernetes | The same, but data or rules require your own servers | You also run and upgrade the cluster |

## Checks

| Level | Proves | Tool examples |
| --- | --- | --- |
| Static | The code is valid | `terraform validate` or `tofu validate`, tflint, `docker compose config`, hadolint, kubeconform, actionlint, shellcheck |
| Policy | Security measures are in the code | Checkov, Trivy, OPA/Conftest, Kyverno |
| Plan | Only what is expected is created, and nothing is destroyed | Assertions on the plan's JSON |
| Integration | The scenario works | Terratest, kind or k3d clusters, smoke tests after deploy |
| Recovery | Rollback and restore work in the required time | A scripted rollback and restore per release |

A check is named `test_<operation>__<case>`, which links it to its operation, or kept under a path with its scenario, such as `tests/UC-003_rollback/`, which links it to the scenario only.

## Project knowledge

`tools/dio_knowledge.py` reads the DevOps documents and also reports a decision the developer has not made, a security measure without a check, an alert without an owner or runbook, and, once modules are designed, a requirement that nothing answers or a scenario with a strict order and no sequence diagram. In a document you have started, it reports a diagram that is missing, still the template's example, or without today, proposed or built in its title.

## Files to copy

Copy `templates/docs/` as `docs/`, then `templates/devops/docs/` over it, and delete the software-only `user-stories.md`, `use-cases.md`, `data-design.md`, `class-diagram.md` and `sequence/UC-000-template.md`. Keep `security/asvs-map.md` only when the project exposes a web interface or API.

## Software and infrastructure in one project

If the application only needs a repository, a pipeline and simple environments, the software profile is enough: its infrastructure commits cover them. If the infrastructure has needs of its own, such as a cluster, several environments or monitoring and reports, use both together, with the [combined prompt](../templates/project-instructions-combined.md).

Both parts share the documents, the numbering and the seven gates. The developer approves each gate once, when both parts are ready.

| Gate | Application | Infrastructure |
| --- | --- | --- |
| G1 | Requirements, queries | Discovery first, then requirements |
| G2 | User stories | Operational scenarios |
| G3 | Use cases | Solution architecture |
| G4 | Data design, sequence diagrams, class diagram | Security, monitoring, detailed design |
| G5 | Skeleton and failing tests | Foundation and failing checks |
| G6 | Use cases, one at a time | Scenarios, one at a time, starting with an environment to deploy to |
| G7 | Release | Readiness and production |

Copy both sets of documents and delete none. `traceability.md` then needs both tables: add the one from `templates/docs/traceability.md` under the DevOps one.
