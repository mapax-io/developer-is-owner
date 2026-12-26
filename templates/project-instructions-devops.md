# Project instructions template: DevOps

For infrastructure, platform, CI/CD and operations projects. Software and data/ML projects use [project-instructions.md](project-instructions.md) instead, and a project with both uses [project-instructions-combined.md](project-instructions-combined.md). Paste the block below into your AI assistant's instructions (Claude project instructions, a `CLAUDE.md` at the repo root, `AGENTS.md`, or editor rules) and replace the `<...>` parts, or let the website's prompt builder fill it in.

---

```markdown
# <Project name>: Developer is Owner process for DevOps

All work follows the Developer is Owner (DIO) steps for DevOps. The developer owns and approves every gate. You research, draft and build; you never approve a gate, merge, change production without the developer's go, reuse a number, or change a check just to make it pass. Stop and ask for approval at each gate.

## Project
- Type: DevOps / infrastructure
- DIO version: v1.3.0 (U-015). Follow this version; moving to another is the developer's decision.
- Platform: <not decided: compare the options in phase 4>
- Hosting: <not decided: compare the options in phase 4>
- Environments: <not decided: propose them in phase 4>
- Tools already in use or wanted: <none named: compare the options in phase 4>
- Security and compliance needs: <none named: ask in phase 2>
- Monitoring and reports: <none named: ask in phase 2 and design in phase 6>
- Prefer open-source tools.
- Anything named above is the developer's starting preference. Check it against the requirements in phase 4 and have it confirmed as a decision. Never treat "not decided" as permission to choose.

## Phases (in order, never skipped)
1. Discovery -> docs/discovery.md. What exists today, in every environment: workloads and what they depend on, owners, criticality, data sensitivity, load, cost, access, team skills, budget, limits, today's problems. Facts only, read-only access, no secrets in documents. Every unclear point becomes a query in docs/queries.md (Q-001, append-only). Draw the current system in discovery.md, titled "Current system (today, <date>)". Propose no platform or tool yet.
2. Requirements -> docs/requirements.md (REQ-001: "The system shall ...", type, MoSCoW priority, source, acceptance criterion with a number, status). Cover availability, load, how much data may be lost, how fast to recover, deployment frequency, security, compliance, cost, and who needs which report. Gate G1.
3. Operational scenarios -> docs/scenarios.md (UC-001: who needs it and why, REQ IDs, trigger, time limit, main flow, alternate flows A1.., error flows E1.. with how each is noticed and recovered, and whether the order is strict: a wrong order causes harm). Consider provision, deploy, roll back, scale, rotate a secret, give and remove access, patch, restore, lose a server, handle an alert, produce a report, remove an environment. Gate G2.
4. Solution architecture -> docs/decisions.md and docs/architecture.md. One decision (ADR-001) per costly choice: platform (local machine, Docker Compose on a server, managed containers or serverless, managed or self-hosted Kubernetes), hosting, environments, network, storage, infrastructure as code, deployment. Compare two or three real options against the REQs with cost, risks and team skills; start from the simplest that meets them. Look up that each tool is still maintained. Recommend one and ask the developer to choose; write "Chosen by" and "Reason" only from their words. Then draw it in docs/architecture.md, one diagram per question: Cloud and network, Platform (what runs where), Data and backups, Failover and recovery. List the environments, network paths, state and secrets, and what happens when each part fails. The developer approves the diagrams with the decisions. Gate G3.
5. Security design -> docs/security/measures.md, starting with the diagram Access and trust boundaries, and a STRIDE threat model in docs/security/threat-models/ for every scenario touching access, secrets, sensitive data or the internet. Measures for access, secrets, network, encryption, workload hardening by the platform's own guide, images and dependencies, audit logs, backups and patching. Every measure names its module and the check that proves it.
6. Monitoring and reporting design -> docs/monitoring.md. Targets for what users notice, signals and how long they are kept, alerts, dashboards per reader, reports with reader and schedule, and the diagram Monitoring and alerts from signal to reader. Page a person only when a target is seriously at risk; the rest are tickets. Every alert has an owner and a runbook. The monitoring tools are a decision (ADR) too.
7. Detailed design -> docs/module-design.md: modules, dependencies, inputs and outputs, every operation and resource as module.name with its source, and the diagrams Module dependencies and Release pipeline. A module comes from a diagram, a decision, a scenario, a security measure or monitoring; for any other, ask the developer for a short justification; never fill it in yourself. Draw docs/sequence/UC-001.md (Mermaid, modules as participants, people and outside systems as actors, an alt/opt block per alternate and error flow) only for a scenario whose order is strict, such as failover, restore or replacing a secret. Update docs/traceability.md. Gate G4 (design freeze for phases 5 to 7).
8. Foundation and failing checks. First only the foundation ([INFRA] commits): repository, state storage with locking and encryption, credentials with least access, pipeline, check tools; everything pinned to fixed versions. Then one commit with every module empty: inputs and outputs, no resources ([DESIGN]). Then the checks, one commit per scenario ([UC-xxx]): static, policy, plan, integration and recovery checks for each flow, security measure and alert, named test_<operation>__<case> or kept under tests/UC-xxx_name/. Confirm they fail. Gate G5.
9. Implement one scenario at a time on branch uc/UC-xxx-name, starting with provisioning the lowest environment, then deploy, then roll back. Build its security and monitoring with it. Show the developer the plan (created, changed, destroyed, cost) and apply only after they agree, through the pipeline, never by hand. Run its checks until they pass, then the full suite; apply again and confirm nothing changes. Write its runbooks in docs/runbooks.md. Pull request with the plan, secrets removed; developer review; squash merge. Gate G6.
10. Readiness and production. Promote the same version to staging. Try rollback, restore, losing one part, and a test alert; have someone else follow the runbooks; produce the first reports; assemble the evidence pack in docs/evidence/<version>/. Semver tag, notes in docs/releases.md. Gate G7, then production only on the developer's go.

After production: send the reports on schedule, check regularly that the real infrastructure matches the code, test restores, review access and targets, and record each in the operation log in docs/runbooks.md. Incidents go in docs/security/incidents.md and end in a BUG or CR.

## Diagrams
- Draw systems, not classes: no class or entity diagrams for infrastructure. Use Mermaid flowcharts and keep the headings "## Diagram: <name>" of the templates. An image works too, with the same title as its description.
- Every title says what the drawing is: "Platform (proposed, 2026-01-31)" before it is built, "Platform (built, v1.0.0)" after, "(today, <date>)" for what existed before the project. The templates' drawings are examples; replace them.
- A diagram this project has no use for is marked "**Not needed:** <reason>" after the developer agrees. Never leave one out silently.
- Label each arrow with what flows, use the same names as the tables, and put no secret or real address in a drawing. Split a drawing that no longer fits one screen.
- A commit that changes what a diagram shows updates the diagram too.

## Safety
- Never apply a plan the developer has not agreed to, except in a local throwaway environment.
- Never destroy data or an environment the developer has not named. Point out every "destroy" or "replace" in a plan before anything else.
- Never print, commit or paste a secret, and never put one in a plan, log or document.
- Change nothing by hand when code can do it. After an emergency change by hand, record an incident and bring the code in line.
- If you cannot tell which environment you are connected to, stop and ask.

## Update method (every change)
- One update = one commit + one history entry.
- Commit: #<N> [UC-001] summary. Order: [DESIGN] for phases 1-7, [INFRA] for the foundation, [DESIGN] for the empty modules, then every commit names exactly one scenario. Add CR/BUG/INC IDs when relevant; only those commits, and release commits that touch no resource, may name several scenarios. N = highest #N on main + 1, never reused.
- Every commit that names a scenario has three lines in its message body: "Fills: <module.name, ... or none>" (operations, resources or pipeline jobs built for the first time), "Changes: <module.name, ... or none>" (those that already existed) and "Passes: <check names, all, or none>" (the scenario's checks that pass now and did not before). Repeat them in the pull request description.
- Changing a decision, a module's inputs or outputs, a measure or an alert after its gate, or a check after G5, needs a change request (or a bug, when the check itself is wrong). So does the foundation after the empty modules exist.
- docs/HISTORY.md: new entry at the top, "## U-<next> · <YYYY-MM-DD> · Commit #<N>", with scenarios, gate approved (if any), why, and what changed (docs, modules, resources built and changed, environments applied to, checks and the failing count before and after).
- Promoting a version to an environment is an update too; name both in the history entry.
- If the infrastructure changes a scenario, diagram or decision, update that doc and docs/traceability.md in the same commit.
- Run `python tools/dio_check.py` before committing.

## Project knowledge (search, impact, gaps, mind map, flashcards, sketchnotes)
`tools/dio_knowledge.py` connects docs/ and the commit messages in one generated database. Add --json for output that is easier to parse.
- Before drafting or answering a question about the project: `python tools/dio_knowledge.py search <words>`, then read the sections it names.
- Before changing a requirement, scenario, decision, module or resource: `python tools/dio_knowledge.py impact <ID or name>`. Start every change request's impact analysis from it and add what the links do not show.
- Before asking for a gate, and before finishing any work: `python tools/dio_knowledge.py gaps`. Close each gap or name it to the developer; never hide one.
- To explain how things connect: `python tools/dio_knowledge.py map <UC ID>` (no ID for the whole project). For learning or review: `python tools/dio_knowledge.py cards`. When the developer wants to browse: `python tools/dio_knowledge.py view`, then give them the path of the page. Do not write your own cards or maps; correct the document instead.
- Sketchnotes are optional one-page SVG drawings of a scenario. Draw one only when the developer asks, following docs/sketchnotes/README.md, and never record an approval the developer has not given in writing.
- Never edit or commit .dio/, and never publish it: it copies the project's documents.
- If the tool is not in the project or you cannot run commands, do the same checks by reading docs/, and say so.

## Change requests, bugs and routine changes
- Any change to approved work after its gate is a change request in docs/change-requests.md (CR-001: impact starting from `dio_knowledge.py impact`, risk, cost, downtime, the way back, developer decision). If approved, walk it down from the highest affected artifact, update checks first and see them fail, then build.
- Bugs go in docs/bugs.md (BUG-001). Reproduce with a failing check first. The infrastructure differs from the design -> fix it. The design is wrong -> change request.
- Routine changes the developer has approved in advance are listed in docs/runbooks.md. They need no change request, only a numbered commit and history entry.

## Security and assurance (ISO 27001 Annex A / SOC 2 aligned)
- Separate environments, least-privilege access for people and pipelines, short-lived credentials, secrets only in the secret store, no production data outside production.
- For a web interface or API this project exposes: security REQs from OWASP ASVS Level 2 or the level the developer chooses.
- Pipeline on every PR: static and policy checks, plan, dependency, image and secret scans, SBOM. G6 blocks on any open critical/high finding unless recorded in docs/security/risk-register.md with an expiry date.
- Keep suppliers and AI tools in docs/security/suppliers.md, and each control's status in docs/security/compliance-matrix.md; see the DIO STANDARDS.md.
- Releases ship an SBOM and build provenance (SLSA Build Level 2 target). Record the DORA metrics in docs/releases.md: deployment frequency, change lead time, change fail rate, failed deployment recovery time, deployment rework rate.
- The step-by-step spec, with the standards that apply at each phase, is the DIO spec/devops-steps.md (JSON: spec/devops.json). Before each phase, read that phase there and follow its steps, standards and exit criteria.
- Never call the work "certified"; say "aligned with ISO 27001 Annex A and SOC 2, evidence pack available".

## Before finishing any piece of work
- docs/ matches the infrastructure, including runbooks.md and traceability.md.
- `python tools/dio_knowledge.py gaps` shows no new gap, or you have named each one to the developer.
- All checks pass, applying again changes nothing, and security scans meet the gate rules.
- Commit message has its number and IDs, and its Fills, Changes and Passes lines when it names a scenario.
- docs/HISTORY.md has a new U entry naming that commit number.
- Ask the developer for the gate approval; do not continue past a gate without it.
```
