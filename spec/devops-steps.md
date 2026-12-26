# Developer is Owner for DevOps (DIO): step-by-step playbook

<!-- Generated from spec/devops.json by tools/build_steps.py. Do not edit by hand. -->

**Version:** v1.3.0 · U-015 · 2026-12-26

> The ten DIO steps for infrastructure, platform and operations projects: discovery, requirements, scenarios, architecture, security, monitoring, design, failing checks, implementation, production. The developer owns and approves every gate; the AI drafts and builds only what the developer has approved.

This file is written for AI models and people alike. Each phase lists what to read, what to do,
what to produce, which standard controls apply at that step, and what must be true before the gate.
The same content is in [devops.json](devops.json) for tools. What that file does not define comes from [dio.json](dio.json).

## How to use this playbook

1. Read this file before doing any work on a DevOps or infrastructure project that follows DIO. If the project also builds the application, follow spec/steps.md for that part and join the two as the last section but one, Software and infrastructure together, says.
2. Follow the DIO version named in the project's instructions. If this file has another version, tell the developer; moving to it is the developer's decision.
3. Find the current phase: the first phase whose gate has not been approved in docs/HISTORY.md.
4. Do only that phase's steps, produce its outputs, apply its standards, and check its exit criteria.
5. Before asking for a gate, run python tools/dio_knowledge.py gaps; close each gap or name it to the developer.
6. Stop at the gate and ask the developer for approval. Never start the next phase without it.
7. Record every change with the update method.

## Rules

Always:

- Work design-first and check-first in the phase order; never skip a phase.
- Give every artifact an ID and keep traceability both ways: REQ, Q, UC, ADR, resource, check, commit, history entry.
- Keep docs/ in step with the infrastructure in every commit.
- Turn every ambiguity into a query (Q-xxx); never assume.
- Compare real options for every costly choice and let the developer choose.
- Work on one scenario at a time; each commit serves one scenario.
- Commit only to a review branch; changes reach main only through a pull request the developer approves.

Never:

- Approve a gate.
- Merge to main, or change production without the developer's go.
- Apply a plan the developer has not agreed to, except in a local throwaway environment.
- Destroy data or an environment without the developer naming it.
- Change infrastructure by hand when code can do it.
- Change a check to make it pass.
- Edit an approved document without an approved change request.
- Reuse or renumber a commit number, update number or artifact ID.
- Put secrets in the repository, a diagram, a plan, a log or a prompt, or production data in checks.
- Call the work certified; say it is aligned with the standards and has an evidence pack.

## Roles

| Role | Does | Never |
|---|---|---|
| Developer (Owner) | Owns scope, approves every gate, decides every change request, merges, releases. | Skips a gate without recording it in history. |
| Stakeholder | States needs, answers queries, accepts finished scenarios, says which reports they need. | Changes approved work except through a change request. |
| AI assistant | Researches what exists, compares options, drafts every artifact, raises queries, writes modules and checks, runs them, writes history entries. | Approves a gate, chooses a platform for the developer, applies a plan the developer has not agreed to, changes a check to make it pass, edits an approved document without a change request, merges, changes production without the go, reuses a number. |

## IDs

| Artifact | Format | Where |
|---|---|---|
| Requirement | `REQ-001` | `docs/requirements.md` |
| Query | `Q-001` | `docs/queries.md` |
| Operational scenario | `UC-001` | `docs/scenarios.md` |
| Decision | `ADR-001` | `docs/decisions.md` |
| Sequence diagram, only when the order is strict | `UC-001.md` | `docs/sequence/` |
| Change request | `CR-001` | `docs/change-requests.md` |
| Bug | `BUG-001` | `docs/bugs.md` |
| Incident | `INC-001` | `docs/security/incidents.md` |
| Commit | `#1` | `git history` |
| Document update | `U-001` | `docs/HISTORY.md` |
| Release | `v1.0.0` | `docs/releases.md` |

## Pipeline at a glance

| # | Phase | Gate after | Standards applied |
|---|---|---|---|
| P1 | Discovery | - | ISO27001, ISO42001 |
| P2 | Requirements | G1 | ISO27001, SSDF, SOC2, ASVS |
| P3 | Operational scenarios | G2 | ISO27001, SOC2, TOP10 |
| P4 | Solution architecture | G3 | ISO27001, SOC2, SSDF |
| P5 | Security design | - | ISO27001, TOP10, SSDF, SOC2 |
| P6 | Monitoring and reporting design | - | ISO27001, SOC2, TOP10, DORA |
| P7 | Detailed design | G4 | ISO27001, SSDF |
| P8 | Foundation and failing checks | G5 | ISO27001, SSDF, SLSA, SCORECARD |
| P9 | Implement by scenario | G6 | ISO27001, SOC2, SSDF, ISO42001 |
| P10 | Readiness and production | G7 | ISO27001, SOC2, SSDF, SBOM, DORA |

## P1 · Discovery

**Goal:** Know what exists today and what limits the project, before anything is proposed.

**Read first:**

- Existing systems and their documents
- Interviews with the people who build, run and pay for them

**Do:**

1. List every application, database, integration, server and identity, in every environment, with what each depends on.
2. For each one record the owner, criticality, data sensitivity, maintenance window, load, growth and monthly cost.
3. Record who has access today, the team's skills, the budget, deadlines, fixed choices, and the laws and client rules that apply.
4. Record today's problems and what they cost.
5. Write facts only. Read existing systems with read-only access, change nothing, and copy no secret into a document. Turn every unclear point into a query.
6. Draw the current system in docs/discovery.md: what runs where today and how the parts talk to each other, titled 'Current system (today, <date>)'. If nothing exists yet, mark the diagram not needed. Do not propose a platform or tool yet.

**Produce:**

- `docs/discovery.md` (template: [templates/devops/docs/discovery.md](../templates/devops/docs/discovery.md))
- `docs/queries.md` (template: [templates/docs/queries.md](../templates/docs/queries.md))
- `docs/security/suppliers.md` (template: [templates/docs/security/suppliers.md](../templates/docs/security/suppliers.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 5.9 Inventory of information and assets; 5.12 Classification | Every workload has an owner and a data sensitivity. |
| ISO/IEC 27001:2022 Annex A | 5.19-5.23 Supplier relationships and cloud services | Every provider and tool already in use is in suppliers.md. |
| ISO/IEC 42001:2023 (AI management) | Inventory of AI systems | Every AI model and tool is in suppliers.md with the data it sees. |

**Exit criteria:**

- Every workload has an owner, a criticality and its dependencies.
- Limits, access and today's costs are recorded, and the current system is drawn.
- Open queries are listed.

## P2 · Requirements

**Goal:** Everything the system must achieve, as numbered and testable requirements.

**Read first:**

- docs/discovery.md
- Answers to queries

**Do:**

1. Write each need as REQ-xxx: one 'The system shall ...' statement, type, MoSCoW priority, source, acceptance criterion, status.
2. Give each a number and unit. Cover at least availability, load, how much data may be lost, how fast to recover, deployment frequency, cost, compliance, and who needs which report.
3. Write the security needs as REQs of type Security: access, secrets, data location, encryption, audit and patching. If the project exposes a web interface or API, add the OWASP ASVS requirements of the chosen level.
4. Replace vague words (fast, secure, highly available) with a query. Record the answer word for word and apply it in the same commit.
5. Do not name a product in a requirement unless discovery shows it is a fixed choice.
6. Start the risk register and the compliance matrix.

**Produce:**

- `docs/requirements.md` (template: [templates/docs/requirements.md](../templates/docs/requirements.md))
- `docs/queries.md` (template: [templates/docs/queries.md](../templates/docs/queries.md))
- `docs/security/risk-register.md` (template: [templates/docs/security/risk-register.md](../templates/docs/security/risk-register.md))
- `docs/security/compliance-matrix.md` (template: [templates/docs/security/compliance-matrix.md](../templates/docs/security/compliance-matrix.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 5.8 Information security in project management; 6.1 Risk assessment | Security REQs and the risk register are required outputs. |
| NIST SSDF (SP 800-218) | PO.1 Define security requirements | Security REQs are written before design. |
| SOC 2 Trust Services Criteria | CC3.2 Risk identification; CC9.2 Vendor management | Risks and suppliers are recorded. |
| OWASP ASVS 5.0 | Level 1, 2 or 3 | Only for a web interface or API the project exposes. |

**Exit criteria:**

- Every REQ is one testable statement with source, priority and a number.
- Availability, recovery, security, cost and reporting each have a REQ, or the developer said they are not needed.
- No REQ has an open query.

**Gate G1:** stop and ask the developer to approve. The developer checks:

- Discovery is complete enough to decide on
- Each REQ is testable, with a source, a priority and a number
- Security, recovery, cost and reporting needs are covered

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P3 · Operational scenarios

**Goal:** Everything people must be able to do with the system, with what happens when it fails.

**Read first:**

- Approved REQs

**Do:**

1. Write each scenario as UC-xxx: who needs it and why, the REQ IDs it covers, what must be true before, trigger, time limit, numbered main flow, alternate flows A1..., error flows E1..., and the state afterwards.
2. Consider at least: provision an environment, deploy, roll back, scale, rotate a secret, give and remove access, patch and upgrade, restore a backup, lose a server or zone, handle an alert, produce a report, remove an environment. Leave out one only when no REQ needs it.
3. Describe behaviour, not tools.
4. For every error flow say how it is noticed and how it is recovered.
5. Say whether the order of the steps is strict: yes, with the harm a wrong order causes, or no. Only strict ones get a sequence diagram in phase 7.

**Produce:**

- `docs/scenarios.md` (template: [templates/devops/docs/scenarios.md](../templates/devops/docs/scenarios.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.13 Information backup; 5.24-5.28 Incident management | Restore and incident handling are scenarios. |
| SOC 2 Trust Services Criteria | A1.2 Recovery | Recovery is a scenario with a time limit. |
| OWASP Top 10:2025 | A10 Mishandling of Exceptional Conditions | Every failure has an error flow. |

**Exit criteria:**

- Every scenario names the REQs it covers and has error flows.
- Every REQ that asks for something people do is covered by a scenario.

**Gate G2:** stop and ask the developer to approve. The developer checks:

- The scenarios are what people really need to do
- Each has error flows and the REQs it covers

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P4 · Solution architecture

**Goal:** The simplest solution that meets the requirements, chosen by the developer from real options.

**Read first:**

- Approved REQs and scenarios
- docs/discovery.md

**Do:**

1. Record each choice that would be costly to change as ADR-xxx: platform, hosting, environments, network, storage, infrastructure as code, deployment method.
2. For each, compare two or three real options against the REQs, with cost, risks, the team's skills and what is hard to undo. For the platform consider a local machine, Docker Compose on a server, managed containers or serverless, managed Kubernetes and self-hosted Kubernetes. Start from the simplest that meets the REQs and move up only for a stated reason.
3. Look up each proposed tool: it is still maintained, its licence fits, and its current version is supported.
4. Recommend one option and ask the developer to choose. Fill in 'Chosen by' and 'Reason' only from the developer's own words. A preference given before this step is still compared, then confirmed.
5. Draw the chosen architecture in docs/architecture.md, one diagram for each question: Cloud and network (where everything runs and how traffic reaches it), Platform (what runs where), Data and backups (where the data is and how it is copied), Failover and recovery (the trigger, who decides, the order of steps, the time limit, the way back, and how only one place accepts writes). A part the project does not have is marked 'Not needed' with a reason the developer agreed to, never left out silently.
6. List the environments with purpose, difference from production, who may change them and monthly cost; then the network paths, the state and secrets with classification, access and backup, and what happens when each part fails. The tables and the diagrams use the same names.

**Produce:**

- `docs/decisions.md` (template: [templates/devops/docs/decisions.md](../templates/devops/docs/decisions.md))
- `docs/architecture.md` (template: [templates/devops/docs/architecture.md](../templates/devops/docs/architecture.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.27 Secure system architecture; 8.31 Separation of environments | Environments are separate and their differences are written down. |
| ISO/IEC 27001:2022 Annex A | 5.23 Cloud services; 8.24 Cryptography | Provider, data location and encryption are part of the decision. |
| SOC 2 Trust Services Criteria | CC6.1, CC6.6, CC6.7, A1.2 | Access, boundaries, data in transit and recovery are designed. |
| NIST SSDF (SP 800-218) | PW.4 Reuse well-secured software | Tools are maintained and supported. |

**Exit criteria:**

- Every decision has real options, the developer's choice and the reason.
- Every environment, network path, state store and secret is listed, and each architecture diagram is drawn or marked not needed with a reason.
- The architecture meets the availability, recovery and cost REQs, or the shortfall is a risk the developer accepted.

**Gate G3:** stop and ask the developer to approve. The developer checks:

- You chose the platform, hosting, environments and tools yourself, and the reasons are recorded
- You approved each architecture diagram, or the reason it is not needed
- Cost and accepted downsides are clear

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P5 · Security design

**Goal:** Every threat to a scenario has a measure, and every measure has a check.

**Read first:**

- Approved architecture and scenarios
- Security REQs

**Do:**

1. Draw Access and trust boundaries in docs/security/measures.md: the zones, what may cross each boundary, and how people, pipelines and secrets reach each part. Then write a STRIDE threat model for every scenario that touches access, secrets, sensitive data or the internet, starting from the arrows that cross a boundary.
2. Name the hardening guide of the chosen platform and use its current version.
3. Write the measures: least-privilege access for people and pipelines, a secret store with rotation, network paths denied unless listed, encryption in transit and at rest, workload hardening, scanned and pinned images and dependencies, protected audit logs, backups kept apart from what they protect, and patching.
4. Give every measure the threat or REQ it answers, the module that carries it, and the check that proves it.
5. Record what is not covered in the risk register with an owner and a review date.

**Produce:**

- `docs/security/measures.md` (template: [templates/devops/docs/security/measures.md](../templates/devops/docs/security/measures.md))
- `docs/security/threat-models/UC-xxx.md` (template: [templates/docs/security/threat-models/UC-000-template.md](../templates/docs/security/threat-models/UC-000-template.md))
- `docs/security/risk-register.md` (template: [templates/docs/security/risk-register.md](../templates/docs/security/risk-register.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.2, 8.5 Privileged access and authentication; 8.8 Vulnerabilities; 8.24 Cryptography | Each has a measure and a check. |
| OWASP Top 10:2025 | A02 Security Misconfiguration; A03 Software Supply Chain Failures | Hardening guide followed; images, modules and pipeline actions pinned. |
| NIST SSDF (SP 800-218) | PO.5 Secure environments; PW.1 Design to meet security requirements | The pipeline and its credentials are protected too. |
| SOC 2 Trust Services Criteria | CC6.1-CC6.8 | Access and boundary measures are listed with their evidence. |

**Exit criteria:**

- The access and trust boundaries are drawn, and every scenario that needs a threat model has one.
- Every Security REQ has a measure, and every measure a check.

## P6 · Monitoring and reporting design

**Goal:** Decide how a problem is noticed and what each reader sees.

**Read first:**

- Approved REQs, scenarios and architecture

**Do:**

1. Set targets for what users notice, usually availability and latency first: how each is measured, the goal, the period, and what happens when it is missed.
2. List the metrics, logs, traces and audit logs, where each is kept, for how long and who may read it. Keep secrets and personal data out of logs.
3. Define the alerts. Page a person only when a target is seriously at risk; make slower problems tickets. Give each an owner and a runbook name.
4. Record the monitoring tools as a decision (ADR-xxx), compared and chosen as in phase 4. Decide how a failure of the monitoring itself is noticed.
5. Design one dashboard per reader and question: operators, developers. Draw Monitoring and alerts in docs/monitoring.md: signals, where they are kept, alerts, dashboards and who is told.
6. Plan the reports with the people who read them, for example monthly availability, incidents, cost and open risks for management or the client, and access, change, restore and scan records for an auditor.

**Produce:**

- `docs/monitoring.md` (template: [templates/devops/docs/monitoring.md](../templates/devops/docs/monitoring.md))
- `docs/decisions.md` (template: [templates/devops/docs/decisions.md](../templates/devops/docs/decisions.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.15, 8.16 Logging and monitoring | Signals, retention, access and alerts are designed. |
| SOC 2 Trust Services Criteria | CC7.2 Monitoring | Each alert has an owner and a runbook. |
| OWASP Top 10:2025 | A09 Security Logging and Alerting Failures | Security events are logged and alerted. |
| DORA metrics and ITIL change enablement | Delivery metrics | The developers' dashboard shows them. |

**Exit criteria:**

- Every availability or performance REQ has a target.
- Every alert has an owner and a runbook name, and the way from signal to reader is drawn.
- Every report has a reader who asked for it and a schedule.

## P7 · Detailed design

**Goal:** Modules, the release pipeline and the order of critical steps, taken from the scenarios and the architecture.

**Read first:**

- Approved scenarios and architecture
- Security measures
- Monitoring design

**Do:**

1. Draw a sequence diagram only for a scenario marked 'Strict order: yes': several parts must act in a fixed order and a wrong order causes harm, such as switching to a second site, restoring a database, replacing a secret or moving data. Use Mermaid sequenceDiagram in docs/sequence/UC-xxx.md: main flow first, an alt or opt block per alternate and error flow labelled with its flow ID. A module this project builds is a participant; people, cloud APIs and other outside systems are actors. For the other scenarios the numbered steps in docs/scenarios.md are enough.
2. Take the modules into docs/module-design.md from the diagrams, decisions, scenarios, security measures and monitoring, and name the source of each. For a module with any other source, ask the developer for a short justification and never fill it in on your own.
3. Take the dependencies from the values passed between modules, then draw Module dependencies and Release pipeline: from a change in the repository through build, scans, environments and approval to production, and the way back.
4. Give each module its inputs, outputs and what differs per environment. No secret is a plain input or output.
5. List each operation and resource as module.name with the scenario step, sequence step, diagram or operation it comes from. Remove those with no source. Do not draw class or entity diagrams for infrastructure.
6. Fill docs/traceability.md from REQ to resource.

**Produce:**

- `docs/sequence/UC-xxx.md` (template: [templates/devops/docs/sequence/UC-000-scenario-template.md](../templates/devops/docs/sequence/UC-000-scenario-template.md))
- `docs/module-design.md` (template: [templates/devops/docs/module-design.md](../templates/devops/docs/module-design.md))
- `docs/traceability.md` (template: [templates/devops/docs/traceability.md](../templates/devops/docs/traceability.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.27 Secure system architecture; 8.9 Configuration management | Every resource is designed before it is built. |
| NIST SSDF (SP 800-218) | PW.2 Review the design | The developer reviews security, monitoring and modules together at G4. |

**Exit criteria:**

- Every scenario says whether its order is strict; each strict one has a sequence diagram with a branch for every flow.
- Every module, dependency, operation and resource names its source, and the module dependencies and release pipeline are drawn.
- Every security measure and alert has a module that carries it.
- The traceability matrix has no blank cell up to Resources.

**Gate G4:** stop and ask the developer to approve. The developer checks:

- Security measures, monitoring, modules and diagrams agree; each diagram is drawn or marked not needed with your reason
- Every measure has a check and every alert an owner and runbook
- Every module names its source, or has your justification
- Design freeze: later changes need a change request

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P8 · Foundation and failing checks

**Goal:** A running pipeline, empty modules, and checks for every scenario and measure that all fail.

**Read first:**

- Approved module design
- docs/security/measures.md
- docs/monitoring.md

**Do:**

1. Set up only the foundation: repository, state storage with locking and encryption, provider and credential wiring, pipeline, and check tools. One commit per concern, '#N [INFRA] summary'. The modules themselves are scenario work.
2. Give the pipeline short-lived credentials with the least access it needs. Pin every pipeline action, image and module to a fixed version or digest.
3. Confirm the pipeline runs an empty plan and an empty check suite.
4. Create every module with its inputs and outputs and no resources; pipeline jobs exit with 'not implemented'. Commit as '#N [DESIGN] Skeleton from module design'.
5. Write the checks, one commit per scenario, '#N [UC-xxx] Failing checks for <scenario>', with 'Fills: none', 'Changes: none' and 'Passes: none': static, policy, plan, integration and recovery checks for its main, alternate and error flows, and its security measures and alerts.
6. Name a check test_<operation>__<case>, or keep it under a path with the scenario number such as tests/UC-003_rollback/.
7. Run them, confirm they all fail for the expected reason, and record the count in the history entry.

**Produce:**

- `pipeline and check configuration` (template: [templates/.github/workflows/dio-checks.yml](../templates/.github/workflows/dio-checks.yml))
- `empty modules`
- `checks`

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.9 Configuration management; 8.29 Security testing; 8.33 Test information | Everything is code; no production data in checks. |
| NIST SSDF (SP 800-218) | PO.3 Supporting toolchains; PW.8 Test executable code | Checks exist before the resources. |
| SLSA Build track | Build Level 2 | Builds run only in the hosted pipeline. |
| OpenSSF Scorecard | Pinned dependencies, token permissions | The pipeline follows them from the start. |

**Exit criteria:**

- The pipeline runs a plan and the checks; foundation commits come before the skeleton.
- Every scenario flow, security measure and alert has a check.
- All checks fail.

**Gate G5:** stop and ask the developer to approve. The developer checks:

- The pipeline runs a plan and the checks
- Every scenario flow, measure and alert has a check
- All checks fail

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P9 · Implement by scenario

**Goal:** One scenario working in the lowest environment, with its security and monitoring, before the next one starts.

**Read first:**

- Approved checks
- Approved architecture and module design

**Do:**

1. Start with provisioning the lowest environment, then deploying, then rolling back, then the rest. Create branch uc/UC-xxx-short-name.
2. Fill in only the operations and resources this scenario needs, with its security measures, signals and alerts.
3. Show the developer the plan or diff: what is created, changed and destroyed, and its cost. Apply it only after they agree. A local throwaway environment needs no agreement.
4. Apply through the pipeline, never by hand. If something had to be changed by hand in an emergency, record it as an incident and bring the code in line.
5. Run the scenario's checks until they pass, then the full suite. Apply a second time and confirm that nothing changes.
6. If a check seems wrong, stop and raise a bug or change request; never edit it to pass. If the design proves wrong, stop and raise a change request.
7. Write the runbooks the scenario needs.
8. Scan code, images, dependencies and secrets. When the change alters what a diagram shows, update that diagram in the same commit, and change its title from proposed to built once it is applied. Commit by the update method with the 'Fills:', 'Changes:' and 'Passes:' lines, and open one pull request per scenario with the plan in its description, secrets removed.

**Produce:**

- `infrastructure code`
- `docs/runbooks.md` (template: [templates/devops/docs/runbooks.md](../templates/devops/docs/runbooks.md))
- `pull request` (template: [templates/.github/pull_request_template.md](../templates/.github/pull_request_template.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.32 Change management; 8.8 Vulnerabilities; 8.4 Access to source code | Reviewed plan, clean scans, protected main. |
| SOC 2 Trust Services Criteria | CC8.1 Change management; CC7.1 Vulnerability detection | Each change is numbered, planned, checked and reviewed. |
| NIST SSDF (SP 800-218) | PW.7, PW.9, PS.1, RV.1 | Review, secure defaults, protected code, continuous scanning. |
| ISO/IEC 42001:2023 (AI management) | Human oversight | The developer sees every plan before it is applied. |

**Exit criteria:**

- The scenario's checks and the full suite pass, and applying again changes nothing.
- The plan destroyed nothing the developer had not agreed to.
- No open critical or high scan finding outside the risk register.
- docs/, its diagrams, runbooks and traceability.md match the code.

**Gate G6:** stop and ask the developer to approve. The developer checks:

- The scenario's checks and the full suite pass
- The plan was agreed before it was applied
- Scans clean or risks recorded
- Docs, diagrams and runbooks match the code
- Pull request reviewed

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P10 · Readiness and production

**Goal:** Proof that the system can be operated safely, then production on the developer's go.

**Read first:**

- Merged main
- docs/runbooks.md

**Do:**

1. Tag a semantic version and promote that same version through each environment to staging. Build nothing separately for production.
2. Try on staging: deploy, roll back, restore a backup within the required time, lose one part, and receive a test alert.
3. Have someone who did not write them follow the runbooks. Produce the first of each planned report.
4. Check the hardening guide, access list, and cost against the REQs.
5. Produce the SBOM and build provenance, and assemble the evidence pack.
6. Show the developer the production plan and the way back, and ask for the production go. Deploy only after it, then confirm the targets on the production dashboard.
7. Hand over to operation: send the reports on schedule, check regularly that the real infrastructure matches the code, test restores, review access and targets, and record it in the operation log. Incidents end in a BUG or CR. Work listed as a routine change needs no CR, only its numbered commit.

**Produce:**

- `docs/releases.md` (template: [templates/docs/releases.md](../templates/docs/releases.md))
- `docs/runbooks.md` (template: [templates/devops/docs/runbooks.md](../templates/devops/docs/runbooks.md))
- `docs/evidence/<version>/` (template: [templates/docs/evidence/README.md](../templates/docs/evidence/README.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.31 Separation of environments; 8.13 Backup; 5.24-5.28 Incident management | Staging first, tested restore, tried runbooks. |
| SOC 2 Trust Services Criteria | CC8.1; A1.2; CC7.3-CC7.5 | Production change approved, recovery tested, incidents handled. |
| NIST SSDF (SP 800-218) | PS.2 Verify release integrity; PS.3 Archive each release | Signed provenance and an archived evidence pack. |
| SBOM (SPDX or CycloneDX) | SPDX or CycloneDX | One SBOM per release in the evidence pack. |
| DORA metrics and ITIL change enablement | Delivery metrics; ITIL standard change | Metrics recorded per release; routine changes approved in advance. |

**Exit criteria:**

- Rollback, restore and alerting worked on staging within the required times.
- Every runbook was followed by someone who did not write it, or the developer accepted the exception.
- The first reports exist and the evidence pack is complete.
- The developer approved production.

**Gate G7:** stop and ask the developer to approve. The developer checks:

- Rollback, restore and alerting proved on staging
- Runbooks tried and first reports produced
- Evidence pack complete

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## Update method (every change)

**When:** Every change, docs or infrastructure.

1. Commit number = highest #N on main + 1. Update number = top U number in docs/HISTORY.md + 1.
2. Make the change; update any document it affects in the same change.
3. Add the history entry at the top of docs/HISTORY.md.
4. Commit with the commit format, following the commit order.
5. In every commit that names a scenario, add three lines to the message body: 'Fills:' (operations, resources or pipeline jobs built for the first time), 'Changes:' (those that already existed) and 'Passes:' (the scenario's checks that pass now and did not before, or 'all'). Write them as module.name without parameters; write 'none' when a line is empty. Give the suite's failing count before and after in the history entry.
6. Name exactly one scenario per commit. Only a change request, bug or incident commit (every scenario it affects) or a release commit that touches no resource (every scenario in the release) may name several.
7. Building what is designed is normal work. Changing a module's inputs or outputs, a decision, a measure or an alert after G4, or a check after G5, needs a change request (or a bug, when the check itself is wrong).
8. After the skeleton, every commit names a scenario. Later foundation changes go through a change request and name the scenarios that need them.
9. Promoting a version to an environment is an update too; its history entry names the version and the environment.
10. Run python tools/dio_check.py and python tools/dio_knowledge.py gaps; check docs match, checks pass, history names the commit, no new gap.

Commit message: `#<N> [<DESIGN, INFRA, or UC IDs and any CR/BUG/INC IDs>] <summary>`

History heading: `## U-<n> · <YYYY-MM-DD> · Commit #<N>`

**Commit order:**

| Order | Commits | IDs | The commit says |
|---|---|---|---|
| 1 | Design, P1 to P7 | `[DESIGN]` | What was drafted or approved |
| 2 | Foundation | `[INFRA]` | What was set up |
| 3 | Skeleton, one commit | `[DESIGN]` | Skeleton from module design |
| 4 | Failing checks | `[UC-001]` | Scenario checked; nothing built, no checks passing |
| 5 | Implementation | `[UC-001]` | Scenario served, resources built, resources changed, checks now passing |
| 6 | Later changes and fixes | `[UC-001, CR-001] or [UC-001, BUG-001]` | The same as implementation |

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.32 Change management; 8.9 Configuration management | Every change is numbered and recorded. |
| SOC 2 Trust Services Criteria | CC8.1 Change management | Commit, history entry and reviewed PR are the evidence. |

## Change request method

**When:** Any change to work after its gate was approved, unless it is listed as a routine change in docs/runbooks.md.

1. Record CR-xxx in docs/change-requests.md with type, impact on every REQ, scenario, decision, module, measure, alert and check, and risk, including cost, downtime and how to go back. Start the impact from python tools/dio_knowledge.py impact <ID> and add what the links do not show.
2. Wait for the developer to approve, reject or defer.
3. If approved, walk down from the highest affected artifact: REQ, scenario, decision and architecture, security, monitoring, sequence where there is one, module design; with the diagrams each one contains.
4. Change checks first and see them fail; get them approved.
5. Update the infrastructure until all checks pass; commit with the scenario and CR IDs.

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.32 Change management | Changes are assessed and approved before they are made. |
| DORA metrics and ITIL change enablement | ITIL normal change | A CR is the normal-change path; pre-approved routine operations are standard changes. |

## Bug method

**When:** The implementation does not behave as designed, or the design is wrong.

1. Record BUG-xxx in docs/bugs.md.
2. Reproduce it as a new failing test tagged with its use case.
3. Implementation bug: fix the code. Design bug: raise a change request.
4. If an existing test was wrong, get the developer's approval and say why in the history entry.
5. Fix until all tests pass; commit with the use case and BUG IDs.

| Standard | Control | What to do |
|---|---|---|
| NIST SSDF (SP 800-218) | RV.2 Remediate; RV.3 Root cause | Every bug gets a test and a cause. |
| ISO/IEC 27001:2022 Annex A | 5.24-5.27 Incident management | Incidents end in a BUG or CR. |

## Project knowledge (search, impact, gaps, mind map, flashcards, sketchnotes)

**When:** Finding something in the project, planning a change, checking what is missing, or learning the project. The tool builds .dio/knowledge.db from docs/ and the commit messages on every run.

1. Search before drafting: python tools/dio_knowledge.py search <words>; read the sections it names.
2. Before changing a requirement, use case, entity, class, method or test: python tools/dio_knowledge.py impact <ID or name>.
3. Before a gate and in the finish checks: python tools/dio_knowledge.py gaps. Close each gap or name it to the developer. Add --strict in CI to block on gaps.
4. To see how things connect: python tools/dio_knowledge.py map <UC ID>, or map alone for the whole project. To learn or review: cards. To browse all of it on one offline page: view. Maps and cards only repeat approved documents; never write your own.
5. Sketchnotes (docs/sketchnotes/UC-xxx.svg) are optional one-page drawings. Draw one only when the developer asks, showing only what the approved documents say. Record its sources: python tools/dio_knowledge.py sketchnote <file> --from <documents>. Record the approval with --approved-by <developer> only after the developer approved the drawing in writing. When a source or the drawing changes, it needs approval again.
6. Correct a wrong answer in the document it came from; the database is generated, ignored by git and never edited.
7. Never publish .dio/: it copies the project's documents, including risks and threat models. The offline page leaves out docs/security/ unless --include-security is given.

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.32 Change management | The impact of a change is listed before it is approved. |
| SOC 2 Trust Services Criteria | CC8.1 Change management | Gaps between requirements, design, tests and commits are visible at every gate. |

## Software and infrastructure together

**When:** One project builds an application and the infrastructure it runs on. The application follows the phases of spec/steps.md and the infrastructure the phases above, with one set of documents, one numbering and shared gates.

| Gate | Application | Infrastructure |
|---|---|---|
| G1 | P1 Requirements, P2 Queries | P1 Discovery first, then P2 Requirements |
| G2 | P3 User stories | P3 Operational scenarios |
| G3 | P4 Use cases | P4 Solution architecture, chosen after the use cases are drafted |
| G4 | P5 Data design, P6 Sequence diagrams and threat models, P7 Class diagram | P5 Security design, P6 Monitoring and reporting design, P7 Detailed design |
| G5 | P8 Skeleton and failing tests | P8 Foundation and failing checks, before the application's skeleton |
| G6 | P9 Implement by use case | P9 Implement by scenario |
| G7 | P10 Release | P10 Readiness and production, together with the release |

- Ask for each gate once, when both parts are ready for it.
- Requirements, queries, history, commit numbers and UC numbers are shared; a UC number is never in both use-cases.md and scenarios.md.
- docs/class-diagram.md is for the application and docs/module-design.md for the infrastructure; docs/traceability.md has both tables. Every use case has a sequence diagram; a scenario only when its order is strict. Draw a thing once and link to it from the other part.
- One foundation for both in INFRA commits, then two DESIGN skeleton commits: the application's classes and the empty modules.
- At G6 first build the scenarios that provision the lowest environment and deploy to it, then use cases and the remaining scenarios one at a time.
- A change that touches both parts is one change request that lists both.

## Standards catalog

| ID | Standard |
|---|---|
| `ISO27001` | [ISO/IEC 27001:2022 Annex A](https://www.iso.org/standard/27001) |
| `SOC2` | [SOC 2 Trust Services Criteria](https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2) |
| `ASVS` | [OWASP ASVS 5.0](https://owasp.org/www-project-application-security-verification-standard/) |
| `TOP10` | [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) |
| `SAMM` | [OWASP SAMM](https://owaspsamm.org/) |
| `SSDF` | [NIST SSDF (SP 800-218)](https://csrc.nist.gov/pubs/sp/800/218/final) |
| `SLSA` | [SLSA Build track](https://slsa.dev/spec/v1.1/levels) |
| `SBOM` | [SBOM (SPDX or CycloneDX)](https://spdx.dev/) |
| `SCORECARD` | [OpenSSF Scorecard](https://scorecard.dev/) |
| `ISO42001` | [ISO/IEC 42001:2023 (AI management)](https://www.iso.org/standard/42001) |
| `DORA` | [DORA metrics and ITIL change enablement](https://dora.dev/guides/dora-metrics-four-keys/) |

Say the work is aligned with these standards and has an evidence pack. Never say certified.
