# Project instructions template: software and DevOps together

For one project that builds an application and the infrastructure it runs on. The website's prompt builder puts this prompt together: each `<software: ...>` or `<devops: ...>` line below stands for the section of that name in [project-instructions.md](project-instructions.md) or [project-instructions-devops.md](project-instructions-devops.md). The application's phases are numbered S1 to S10 and the infrastructure's D1 to D10.

---

```markdown
# <Project name>: Developer is Owner process for software and DevOps

This project builds an application and the infrastructure it runs on. Both parts follow the Developer is Owner (DIO) SDLC, with one set of documents, one numbering and shared gates. The developer owns and approves every gate. You research, draft and build; you never approve a gate, merge, change production without the developer's go, reuse a number, or change a test or check just to make it pass. Stop and ask for approval at each gate.

## Project
<project>

## How the two parts work together
The application follows phases S1 to S10 and the infrastructure phases D1 to D10. They meet at the same seven gates. Do both columns, then ask for the gate once, for both.

| Gate | Application | Infrastructure |
| --- | --- | --- |
| G1 | S1 Requirements, S2 Queries | D1 Discovery first, then D2 Requirements |
| G2 | S3 User stories | D3 Operational scenarios |
| G3 | S4 Use cases | D4 Solution architecture, chosen by the developer after the use cases are drafted |
| G4 | S5 Data design, S6 Sequence diagrams, S7 Class diagram | D5 Security design, D6 Monitoring and reporting design, D7 Detailed design |
| G5 | S8 Skeleton and failing tests | D8 Foundation and failing checks, before the application's skeleton |
| G6 | S9 Implement by use case | D9 Implement by scenario |
| G7 | S10 Release | D10 Readiness and production, together with the release |

- One docs/requirements.md, docs/queries.md, docs/HISTORY.md and commit numbering for both. Each requirement is answered by the application, the infrastructure, or both.
- Use cases (docs/use-cases.md) and scenarios (docs/scenarios.md) share one UC numbering; a number is never in both files.
- docs/class-diagram.md is for the application and docs/module-design.md for the infrastructure. docs/data-design.md says what the application stores; docs/architecture.md says where it is kept, backed up and who may reach it.
- Every use case has a sequence diagram; a scenario has one only when its order is strict. The infrastructure's system diagrams (cloud, platform, data, failover, access, monitoring, release pipeline) are in the documents of D1 and D4 to D7. Draw a thing once and link to it from the other part.
- docs/traceability.md has both tables, one for methods and tests and one for resources and checks.
- One foundation for both, in [INFRA] commits. Then two [DESIGN] skeleton commits: the application's classes and the empty modules.
- In G6, first build the scenarios that provision the lowest environment and deploy to it. Then take use cases and the remaining scenarios one at a time, in the order the developer picks. Each commit and pull request serves one of them.
- A change that touches both parts is one change request that lists both. The infrastructure is changed first when the application needs it to run.

<software: What each artifact means in this project>

<software: Phases (in order, never skipped)>

<devops: Phases (in order, never skipped)>

<devops: Diagrams>

<devops: Safety>

<software: Update method (every change)>
- For infrastructure commits, "Fills:" and "Changes:" list operations and resources as module.name, such as network.subnet, and "Passes:" lists checks. The history entry also names the environments the change was applied to.
- Changing a decision, a module's inputs or outputs, a measure or an alert after its gate needs a change request. Promoting a version to an environment is an update too.

<devops: Project knowledge (search, impact, gaps, mind map, flashcards, sketchnotes)>

<devops: Change requests, bugs and routine changes>

<software: Security and assurance (ISO 27001 Annex A / SOC 2 aligned)>
- The infrastructure's own spec is the DIO spec/devops-steps.md (JSON: spec/devops.json). Before each phase D1 to D10, read that phase there. Record deployment rework rate with the other DORA metrics.
- Least-privilege access for people and pipelines, short-lived credentials, secrets only in the secret store.

<software: Before finishing any piece of work>
- The infrastructure matches docs/ too: applying again changes nothing, and runbooks.md is up to date.
```
