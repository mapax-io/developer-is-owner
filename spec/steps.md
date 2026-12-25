# Developer is Owner (DIO): step-by-step playbook

<!-- Generated from spec/dio.json by tools/build_steps.py. Do not edit by hand. -->

**Version:** v1.2.0 · U-014 · 2026-12-25

> A design-first, test-first, fully traceable SDLC for work done with an AI assistant. The developer owns and approves every gate; the AI drafts and implements only what the developer has approved.

This file is written for AI models and people alike. Each phase lists what to read, what to do,
what to produce, which standard controls apply at that step, and what must be true before the gate.
The same content is in [dio.json](dio.json) for tools.

## How to use this playbook

1. Read this file before doing any work on a project that follows DIO. A DevOps or infrastructure project follows spec/devops.json and spec/devops-steps.md instead; a project with both follows both, joined as spec/devops-steps.md says.
2. Follow the DIO version named in the project's instructions. If this file has another version, tell the developer; moving to it is the developer's decision.
3. Find the current phase: the first phase whose gate has not been approved in docs/HISTORY.md.
4. Do only that phase's steps, produce its outputs, apply its standards, and check its exit criteria.
5. Before asking for a gate, run python tools/dio_knowledge.py gaps; close each gap or name it to the developer.
6. Stop at the gate and ask the developer for approval. Never start the next phase without it.
7. Record every change with the update method.

## Rules

Always:

- Work design-first and test-first in the phase order; never skip a phase.
- Give every artifact an ID and keep traceability both ways: REQ, Q, US, UC, entity, sequence step, method, test, commit, history entry.
- Keep docs/ in step with the implementation in every commit.
- Turn every ambiguity into a query (Q-xxx); never assume.
- Work on one use case, or one named bundle of use cases, at a time; each commit serves one use case.
- Commit only to a review branch; changes reach main only through a pull request the developer approves.

Never:

- Approve a gate.
- Merge to main or deploy to production.
- Change a test to make it pass.
- Edit an approved document without an approved change request.
- Reuse or renumber a commit number, update number or artifact ID.
- Put secrets in the repository or production data in tests.
- Call the work certified; say it is aligned with the standards and has an evidence pack.

## Roles

| Role | Does | Never |
|---|---|---|
| Developer (Owner) | Owns scope, approves every gate, decides every change request, merges, releases. | Skips a gate without recording it in history. |
| Stakeholder | States needs, answers queries, accepts finished use cases. | Changes approved work except through a change request. |
| AI assistant | Drafts every artifact, raises queries, writes skeletons, tests and implementations, runs checks, writes history entries. | Approves a gate, changes a test to make it pass, edits an approved document without a change request, merges, deploys to production, reuses a number. |

## IDs

| Artifact | Format | Where |
|---|---|---|
| Requirement | `REQ-001` | `docs/requirements.md` |
| Query | `Q-001` | `docs/queries.md` |
| User story | `US-001` | `docs/user-stories.md` |
| Use case | `UC-001` | `docs/use-cases.md` |
| Sequence diagram | `UC-001.md` | `docs/sequence/` |
| Change request | `CR-001` | `docs/change-requests.md` |
| Bug | `BUG-001` | `docs/bugs.md` |
| Incident | `INC-001` | `docs/security/incidents.md` |
| Commit | `#1` | `git history` |
| Document update | `U-001` | `docs/HISTORY.md` |
| Release | `v1.0.0` | `docs/releases.md` |

## Pipeline at a glance

| # | Phase | Gate after | Standards applied |
|---|---|---|---|
| P1 | Requirements | G1 | ISO27001, ASVS, SSDF, SOC2, ISO42001 |
| P2 | Queries | - | ISO27001 |
| P3 | User stories | G2 | ASVS |
| P4 | Use cases | G3 | TOP10 |
| P5 | Data design | - | ISO27001, SOC2, TOP10 |
| P6 | Sequence diagrams and threat models | - | ISO27001, TOP10, SSDF, SOC2 |
| P7 | Class diagram | G4 | ISO27001, SSDF |
| P8 | Skeleton and failing tests | G5 | ISO27001, SSDF, ASVS |
| P9 | Implement by use case | G6 | ISO27001, SOC2, SSDF, TOP10, SCORECARD, ISO42001 |
| P10 | Release | G7 | ISO27001, SOC2, SSDF, SLSA, SBOM, SAMM, DORA |

## P1 · Requirements

**Goal:** Every stakeholder need written as one testable requirement.

**Read first:**

- Stakeholder interviews and documents
- Existing system, if any

**Do:**

1. Collect needs from stakeholders and documents.
2. Write each as REQ-xxx: one 'The system shall ...' statement, type, MoSCoW priority, source, acceptance criterion, status.
3. Give non-functional requirements a number and unit.
4. Replace vague words (fast, secure, easy) with a query.
5. Choose the OWASP ASVS level (1, 2 or 3; default 2) and add the applicable ASVS requirements as REQs of type Security.
6. List every supplier and AI tool the project will use.

**Produce:**

- `docs/requirements.md` (template: [templates/docs/requirements.md](../templates/docs/requirements.md))
- `docs/security/asvs-map.md` (template: [templates/docs/security/asvs-map.md](../templates/docs/security/asvs-map.md))
- `docs/security/suppliers.md` (template: [templates/docs/security/suppliers.md](../templates/docs/security/suppliers.md))
- `docs/security/risk-register.md` (template: [templates/docs/security/risk-register.md](../templates/docs/security/risk-register.md))
- `docs/security/compliance-matrix.md` (template: [templates/docs/security/compliance-matrix.md](../templates/docs/security/compliance-matrix.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.26 Application security requirements | Security requirements are REQs with acceptance criteria. |
| ISO/IEC 27001:2022 Annex A | 5.8 Information security in project management | Security REQs are a required output of this phase. |
| ISO/IEC 27001:2022 Annex A | 6.1 Risk assessment; 5.19-5.23 Suppliers | Start the risk register and the supplier register. |
| OWASP ASVS 5.0 | Level 1, 2 or 3 | Each applicable ASVS requirement becomes a Security REQ and a row in asvs-map.md. |
| NIST SSDF (SP 800-218) | PO.1 Define security requirements | Security REQs are written before design. |
| SOC 2 Trust Services Criteria | CC3.2 Risk identification; CC9.2 Vendor management | Risks and suppliers are recorded. |
| ISO/IEC 42001:2023 (AI management) | Inventory of AI systems | Every AI model and tool is in suppliers.md with the data it sees. |

**Exit criteria:**

- Every REQ is one testable statement with source, priority and acceptance criterion.
- Security level chosen; Security REQs written.
- Supplier and risk registers started.
- Open queries listed.

**Gate G1:** stop and ask the developer to approve. The developer checks:

- Each REQ is one testable statement with a source and priority
- Security level chosen and Security REQs approved

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P2 · Queries

**Goal:** Every ambiguity answered by a stakeholder, not assumed.

**Read first:**

- docs/requirements.md

**Do:**

1. For each ambiguity, gap or conflict, add Q-xxx with the REQ IDs it affects, the question and the options.
2. Record the stakeholder's answer word for word, with who answered and when.
3. Apply the answer to requirements.md in the same commit and record the outcome (REQ added, changed, retired or no change).
4. After G1, a query that changes an approved REQ becomes a change request.

**Produce:**

- `docs/queries.md` (template: [templates/docs/queries.md](../templates/docs/queries.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 5.8 Information security in project management | Security questions are queries too, answered before design. |

**Exit criteria:**

- No REQ used by a story has an open query.

## P3 · User stories

**Goal:** Every approved requirement expressed as user stories with testable acceptance criteria.

**Read first:**

- Approved REQs

**Do:**

1. Write US-xxx as 'As a <role>, I want <goal>, so that <benefit>' with the REQ IDs it covers.
2. Write acceptance criteria as Given/When/Then, numbered AC-1, AC-2 ...
3. Check INVEST and split large stories.

**Produce:**

- `docs/user-stories.md` (template: [templates/docs/user-stories.md](../templates/docs/user-stories.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| OWASP ASVS 5.0 | Security REQs | Security REQs get stories or acceptance criteria too (for example login lockout, session expiry). |

**Exit criteria:**

- Every approved REQ is covered by at least one story.
- No story without a REQ.

**Gate G2:** stop and ask the developer to approve. The developer checks:

- Every approved REQ is covered by at least one story

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P4 · Use cases

**Goal:** Every story turned into use cases with main, alternate and error flows.

**Read first:**

- Approved user stories

**Do:**

1. Write UC-xxx with actors, covered US and REQ IDs, preconditions, trigger, numbered main flow, alternate flows A1..., error flows E1..., postconditions and data touched.
2. Map every acceptance criterion to a flow.
3. Describe behaviour, not implementation.
4. Draw the Mermaid use case diagram at the top of use-cases.md.

**Produce:**

- `docs/use-cases.md` (template: [templates/docs/use-cases.md](../templates/docs/use-cases.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| OWASP Top 10:2025 | A06 Insecure Design; A10 Mishandling of Exceptional Conditions | Every failure the use case can meet is an error flow with a defined response. |

**Exit criteria:**

- Every story maps to a use case.
- Every use case has error flows.

**Gate G3:** stop and ask the developer to approve. The developer checks:

- Every story maps to a use case with main, alternate and error flows

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P5 · Data design

**Goal:** Every entity and store exists because a use case needs it, classified and protected.

**Read first:**

- Approved use cases (data touched)

**Do:**

1. Draw the Mermaid erDiagram.
2. Specify each entity: fields, types, nullability, keys, indexes, access policy, classification (public, internal, confidential, PII).
3. Build the CRUD matrix of use cases by entities; remove entities no use case touches.
4. List other stores (vector collections, caches, queues, object storage) with who reads and writes them.
5. State encryption in transit and at rest, and how PII is masked outside production.

**Produce:**

- `docs/data-design.md` (template: [templates/docs/data-design.md](../templates/docs/data-design.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 5.9 Inventory; 5.12 Classification; 5.34 PII; 8.24 Cryptography | Every entity is inventoried, classified, encrypted as needed, PII marked. |
| SOC 2 Trust Services Criteria | CC6.1, CC6.7, C1.1 | Access policy and protection in transit per entity. |
| OWASP Top 10:2025 | A01 Broken Access Control; A04 Cryptographic Failures | Access policy and encryption decided per entity. |

**Exit criteria:**

- Every entity has a classification and an access policy.
- The CRUD matrix has no empty row or column.

## P6 · Sequence diagrams and threat models

**Goal:** Every use case flow drawn as calls between interfaces, with its threats analysed.

**Read first:**

- Approved use cases
- docs/data-design.md

**Do:**

1. Write docs/sequence/UC-xxx.md in Mermaid sequenceDiagram: main flow first, an alt or opt block per alternate and error flow labelled with its flow ID.
2. Use layers and interfaces as participants, not concrete classes.
3. Number every message; show parameters, return types and raised errors.
4. For every use case touching data, authentication or payments, write a STRIDE threat model and check each OWASP Top 10:2025 category.
5. Design the audit log and alerts for auth and admin actions.

**Produce:**

- `docs/sequence/UC-xxx.md` (template: [templates/docs/sequence/UC-000-template.md](../templates/docs/sequence/UC-000-template.md))
- `docs/security/threat-models/UC-xxx.md` (template: [templates/docs/security/threat-models/UC-000-template.md](../templates/docs/security/threat-models/UC-000-template.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.27 Secure system architecture; 8.15, 8.16 Logging and monitoring | Threat model per use case; logging designed in. |
| OWASP Top 10:2025 | A01-A10 | Each category checked in the threat model, with a mitigation and a planned test where it applies. |
| NIST SSDF (SP 800-218) | PW.1 Design to meet security requirements | Mitigations appear in the sequence diagrams. |
| SOC 2 Trust Services Criteria | CC3.2, CC7.2 | Threats and monitoring are recorded. |

**Exit criteria:**

- Every flow of every use case has a sequence diagram branch.
- Every required threat model exists and covers all Top 10 categories.

## P7 · Class diagram

**Goal:** Classes, relations and methods extracted from the sequence diagrams and the other design sources, then drawn, each one traceable.

**Read first:**

- Sequence diagrams
- docs/data-design.md

**Do:**

1. Extract the classes into the 'Extracted classes' table of docs/class-diagram.md, starting with the participants of every sequence diagram: a participant called only by actors becomes a class, any other participant becomes an interface, and parameter and reply types become DTOs. Actors and outside systems are not classes. The same participant in several use cases is one class.
2. Add the classes that sequence diagrams do not show: data models from the data design, an implementation and a factory for each interface from the module structure, and any other class the design needs for any other reason (the list of sources is open). Record the source of every class.
3. For every class that does not come from a sequence diagram, ask the developer for a short justification of why it is needed and record it. You may propose the class and help word the text, but never fill it in on your own. One text may cover a group, such as all factories. Do not draw a class without one.
4. Extract the relations into the 'Extracted relations' table: from messages, the sender's class uses the receiver's interface, and that interface depends on the types its messages carry or return; relations between data models come from the data design; realizes and creates come from the module structure; inheritance is optional and needs its own justification from the developer. Record the source of every relation.
5. Point relations between modules at interfaces, never at another module's implementation.
6. Do not draw a class or relation with no source. Correct a gap in the sequence diagrams or data design there first, then extract again.
7. Draw the Mermaid classDiagram in docs/class-diagram.md from the two tables: interfaces, implementations, a factory per module, DTOs, data models, and any other justified class.
8. Give every method its full signature: typed parameters, return type, errors raised.
9. Fill the trace table: each method and the sequence steps it comes from, or its class's source if the class is not in any sequence diagram (such as a factory's create).
10. Remove methods with neither; add methods for sequence messages with none.

**Produce:**

- `docs/class-diagram.md` (template: [templates/docs/class-diagram.md](../templates/docs/class-diagram.md))
- `docs/traceability.md` (template: [templates/docs/traceability.md](../templates/docs/traceability.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.27 Secure system architecture | Modules behind interfaces, created by factories. |
| NIST SSDF (SP 800-218) | PW.2 Review the design | The developer reviews data design, threat models, sequence and class diagrams together at G4. |

**Exit criteria:**

- Every participant is in the extracted classes table, and every class and relation in the diagram has a row naming its source.
- Every method traces to a sequence step or to its class's source, and every sequence message to a method.
- Every class that does not come from a sequence diagram has a justification from the developer.
- Traceability matrix has no blank cell up to Methods.

**Gate G4:** stop and ask the developer to approve. The developer checks:

- Data design, threat models, sequence and class diagrams agree
- Every class, relation and method traces to its source
- Every class not from a sequence diagram has the developer's justification
- Design freeze: later changes need a change request

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P8 · Skeleton and failing tests

**Goal:** Infrastructure in place, code structure exactly as designed, and tests for every method and flow, all failing.

**Read first:**

- Approved class diagram
- docs/data-design.md
- docs/requirements.md

**Do:**

1. Set up the infrastructure first: only repository setup, dependencies, CI, and environments (with their configuration, secret wiring and empty data stores). One commit per concern, '#N [INFRA] summary'. Include no business logic, no class or method from the class diagram and no tables (they arrive as migrations with the use cases). Name the REQ or data design entry each piece comes from in the history entry.
2. Confirm the project builds and an empty test suite runs locally and in CI.
3. Create every interface, class, factory, DTO and model exactly as the class diagram; every body raises 'not implemented'. Commit as '#N [DESIGN] Skeleton from class diagram'.
4. Write a unit test per method for the normal case and per error flow it takes part in, named test_<method>__<case>, or test_<Class>_<method>__<case> when two classes in the use case share the method name.
5. Write a use case test per main, alternate and error flow, scripted from the sequence diagram.
6. Write a security test for every Security REQ.
7. Tag every test with its use case and commit the tests one use case at a time as '#N [UC-xxx] Failing tests for <use case>', with 'Fills: none', 'Changes: none' and 'Passes: none' in the body.
8. Run the tests, confirm they all fail, and record the count in the history entry.

**Produce:**

- `infrastructure and CI configuration` (template: [templates/.github/workflows/dio-checks.yml](../templates/.github/workflows/dio-checks.yml))
- `source skeleton`
- `tests`

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.29 Security testing; 8.33 Test information | Security tests per Security REQ; no production data in tests. |
| ISO/IEC 27001:2022 Annex A | 8.9 Configuration management | Infrastructure and configuration are code, in numbered INFRA commits. |
| NIST SSDF (SP 800-218) | PW.8 Test executable code | Tests exist before the code. |
| OWASP ASVS 5.0 | Verification | Each ASVS row in asvs-map.md names its test. |

**Exit criteria:**

- The project builds and runs its tests in CI; infrastructure commits come before the skeleton.
- Every method has normal and error-flow tests; every Security REQ has a test.
- All tests fail.

**Gate G5:** stop and ask the developer to approve. The developer checks:

- Infrastructure builds and runs the test suite
- Tests cover each method's normal case and error flows
- All tests fail

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P9 · Implement by use case

**Goal:** One use case implemented until its tests and the full suite pass; a named bundle is delivered one use case after another.

**Read first:**

- Approved tests
- Sequence diagrams

**Do:**

1. Create branch uc/UC-xxx-short-name.
2. Fill in only the methods this use case needs, following its sequence diagram. A method shared by several use cases is filled in under the first one that needs it; later commits list it as changed.
3. Run its tests until they pass, then the full suite.
4. If a test seems wrong, stop and raise a bug or change request; never edit it to pass.
5. If the design proves wrong, stop and raise a change request.
6. Run SAST, dependency, image and secret scans; record accepted findings in the risk register with an expiry date.
7. Commit by the update method: name the use case and write the 'Fills:', 'Changes:' and 'Passes:' lines in the body. Open one pull request per use case with the same lines in its description.

**Produce:**

- `implementation`
- `pull request` (template: [templates/.github/pull_request_template.md](../templates/.github/pull_request_template.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.28 Secure coding; 8.8 Vulnerabilities; 8.4 Access to source code; 8.32 Change management | Scans clean, reviewed PR, protected main. |
| SOC 2 Trust Services Criteria | CC8.1 Change management; CC7.1 Vulnerability detection | Each change is numbered, recorded, tested and reviewed. |
| NIST SSDF (SP 800-218) | PW.5, PW.7, PS.1, RV.1 | Secure coding, code review, protected code, continuous scanning. |
| OWASP Top 10:2025 | A03 Software Supply Chain Failures; A05 Injection | Pinned and scanned dependencies; parameterised queries and hostile-input tests. |
| OpenSSF Scorecard | Branch protection, code review, SAST, pinned dependencies | Repository settings match the gate rules. |
| ISO/IEC 42001:2023 (AI management) | Human oversight | The developer reviews every AI-written change before merge. |

**Exit criteria:**

- The use case's tests and the full suite pass.
- No open critical or high scan finding outside the risk register.
- docs/ and traceability.md match the code.

**Gate G6:** stop and ask the developer to approve. The developer checks:

- Use case and full suite pass
- Scans clean or risks recorded
- Docs match code
- Pull request reviewed

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## P10 · Release

**Goal:** A versioned, evidenced release on staging, then production on the developer's go.

**Read first:**

- Merged main

**Do:**

1. Tag a semantic version on main.
2. Deploy to staging; run DAST and smoke tests.
3. Run and record a restore test.
4. Produce the SBOM and build provenance for each release artifact.
5. Assemble the evidence pack in docs/evidence/<version>/.
6. Write the release notes with the U entries, use cases and DORA metrics.
7. Ask the developer for the production go; deploy only after it.

**Produce:**

- `docs/releases.md` (template: [templates/docs/releases.md](../templates/docs/releases.md))
- `docs/evidence/<version>/` (template: [templates/docs/evidence/README.md](../templates/docs/evidence/README.md))

**Standards at this step:**

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.31 Separation of environments; 8.13 Backup; 8.29 Acceptance testing | Staging first, tested restore, DAST. |
| SOC 2 Trust Services Criteria | CC8.1; A1.2 Recovery | Production change approved by the developer; restore tested. |
| NIST SSDF (SP 800-218) | PS.2 Verify release integrity; PS.3 Archive each release | Signed provenance and an archived evidence pack. |
| SLSA Build track | Build Level 2 | Build in hosted CI with signed provenance. |
| SBOM (SPDX or CycloneDX) | SPDX or CycloneDX | One SBOM per release in the evidence pack. |
| OWASP SAMM | Yearly assessment | At the first production release and yearly, record a SAMM score. |
| DORA metrics and ITIL change enablement | Four keys | Record deployment frequency, lead time, change failure rate and recovery time. |

**Exit criteria:**

- DAST clean on staging, restore test passed.
- Evidence pack complete.
- Developer approved production.

**Gate G7:** stop and ask the developer to approve. The developer checks:

- Staging verified, restore tested
- Evidence pack complete

Do not start the next phase until the approval is recorded in `docs/HISTORY.md`.

## Update method (every change)

**When:** Every change, docs or implementation.

1. Commit number = highest #N on main + 1. Update number = top U number in docs/HISTORY.md + 1.
2. Make the change; update any document it affects in the same change.
3. Add the history entry at the top of docs/HISTORY.md.
4. Commit with the commit format, following the commit order.
5. In every commit that names a use case, add three lines to the message body: 'Fills:' (methods whose 'not implemented' body is replaced for the first time), 'Changes:' (methods that already had a body) and 'Passes:' (the use case's tests that pass now and did not before, or 'all'). Write methods as in the class diagram without parameters; write 'none' when a line is empty. Give the suite's failing count before and after in the history entry.
6. Name exactly one use case per commit. Only a change request, bug or incident commit (every use case it affects) or a release commit that touches no method (every use case in the release) may name several.
7. Filling in a body is normal work. Changing a signature after G4, or a test after G5, needs a change request (or a bug, when the test itself is wrong).
8. After the skeleton, every commit names a use case. Later infrastructure changes go through a change request and name the use cases that need them.
9. Run python tools/dio_check.py and python tools/dio_knowledge.py gaps; check docs match, tests pass, history names the commit, no new gap.

Commit message: `#<N> [<DESIGN, INFRA, or UC IDs and any CR/BUG/INC IDs>] <summary>`

History heading: `## U-<n> · <YYYY-MM-DD> · Commit #<N>`

**Commit order:**

| Order | Commits | IDs | The commit says |
|---|---|---|---|
| 1 | Design, P1 to P7 | `[DESIGN]` | What was drafted or approved |
| 2 | Infrastructure | `[INFRA]` | What was set up |
| 3 | Skeleton, one commit | `[DESIGN]` | Skeleton from class diagram |
| 4 | Failing tests | `[UC-001]` | Use case tested; no methods filled, no tests passing |
| 5 | Implementation | `[UC-001]` | Use case served, methods filled, methods changed, tests now passing |
| 6 | Later changes and fixes | `[UC-001, CR-001] or [UC-001, BUG-001]` | The same as implementation |

| Standard | Control | What to do |
|---|---|---|
| ISO/IEC 27001:2022 Annex A | 8.32 Change management; 8.9 Configuration management | Every change is numbered and recorded. |
| SOC 2 Trust Services Criteria | CC8.1 Change management | Commit, history entry and reviewed PR are the evidence. |

## Change request method

**When:** Any change to work after its gate was approved.

1. Record CR-xxx in docs/change-requests.md with type, impact on every REQ, US, UC, entity, diagram, method and test, and risk. Start the impact from python tools/dio_knowledge.py impact <ID> and add what the links do not show.
2. Wait for the developer to approve, reject or defer.
3. If approved, walk down from the highest affected artifact: REQ, US, UC, data design, sequence, class diagram, skeleton.
4. Change tests first and see them fail; get them approved.
5. Update the implementation until all tests pass; commit with the use case and CR IDs.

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
