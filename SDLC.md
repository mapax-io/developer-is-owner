# Developer is Owner: SDLC handbook

**Version:** v1.3.0 · U-015 · 2026-12-26

The first number is the release, the U-number is the exact update. [RELEASES.md](RELEASES.md) says what each release contains and when the number goes up. A project names the DIO version it follows in its assistant instructions. It moves to a newer one by the update method (§13), and through a change request (§14) when the major number goes up.

Developer is Owner (DIO) is a design-first, test-first lifecycle in which the developer approves every artifact before the next one is built, and an AI assistant only drafts and fills in what the developer has approved.

The terms below use software words (class, method, table). For data/ML projects, read them through the matching profile in [profiles/](profiles/). DevOps and infrastructure projects have their own ten steps (§2, DevOps projects).

## 1. Principles

1. **The developer decides.** The AI drafts requirements, diagrams, tests and code; nothing moves past a gate without the developer's approval.
2. **Design before build, tests before implementation.** No method body, module or pipeline step is written before its use case, diagrams and tests exist.
3. **Everything has an ID and traces both ways.** REQ → Q → US → UC → data → sequence step → method → test → commit → history entry, and back.
4. **Nothing changes silently.** Every change has a numbered commit and a numbered history entry; changes to approved work go through a change request.
5. **The `docs/` folder is the source of truth.** It matches the implementation at every commit.
6. **Small steps.** Work proceeds one use case, or one named bundle of use cases, at a time. Each commit serves one use case.

## 2. Pipeline

```mermaid
flowchart LR
  P1[1 Requirements] -->|G1| P2[2 Queries]
  P2 --> P3[3 User stories]
  P3 -->|G2| P4[4 Use cases]
  P4 -->|G3| P5[5 Data design]
  P5 --> P6[6 Sequence diagrams]
  P6 --> P7[7 Class diagram]
  P7 -->|G4 design freeze| P8[8 Infrastructure, skeleton + failing tests]
  P8 -->|G5| P9[9 Implement by use case]
  P9 -->|G6 review + merge| P10[10 Release]
  P10 -->|G7| Done((Released))
```

No phase starts until the gate before it is approved by the developer. Three methods run alongside the pipeline at all times: the **update method** (§13), the **change request method** (§14) and the **bug method** (§15). The project's documents and commits can be searched and checked at any time (§18). Change requests and bugs re-enter the pipeline at the highest artifact they touch.

### DevOps projects

An infrastructure, platform or operations project follows ten steps of its own. The principles, roles, seven gates, numbering, update, change request and bug methods in this handbook apply to it unchanged; the steps replace §6 to §12c.

| Step | Produces | Gate |
| --- | --- | --- |
| 1. Discovery | What exists today and what limits us | |
| 2. Requirements | Numbered needs, including security, recovery, cost and reporting | G1 |
| 3. Operational scenarios | What people must be able to do, numbered UC-001; they replace stories and use cases | G2 |
| 4. Solution architecture | Platform, hosting, environments and tools, each a decision (ADR-001) the developer chose from real options, and the architecture drawn | G3 |
| 5. Security design | Threat models, and measures with the check that proves each | |
| 6. Monitoring and reporting design | Targets, alerts with owner and runbook, dashboards, reports | |
| 7. Detailed design | Modules and release pipeline, and a sequence diagram only where a wrong order causes harm; steps 5 to 7 are approved together | G4, design freeze |
| 8. Foundation and failing checks | Pipeline, empty modules, failing checks | G5 |
| 9. Implement by scenario | One scenario at a time; the developer agrees to each plan before it is applied | G6 |
| 10. Readiness and production | Proven rollback, restore and alerts, then production; after that, operation | G7 |

System diagrams take the place of entity and class diagrams: current system, cloud and network, platform, data and backups, failover, access, monitoring, release pipeline and module dependencies. Each is drawn, or marked not needed with a reason the developer agreed to. Its title says whether it shows today, a proposal or what is built.

[profiles/devops.md](profiles/devops.md) explains the steps and diagrams, [spec/devops-steps.md](spec/devops-steps.md) gives each one in full, and [templates/project-instructions-devops.md](templates/project-instructions-devops.md) is the assistant's prompt.

A project that builds both an application and its infrastructure uses the software phases and these steps together: one set of documents, one numbering, and each gate approved once for both. Its prompt is [templates/project-instructions-combined.md](templates/project-instructions-combined.md).

## 3. Roles

| Role | Does | May never |
| --- | --- | --- |
| Developer (Owner) | Owns scope, approves every gate, decides every change request, merges, releases | Skip a gate without recording it in history |
| Stakeholder | States needs, answers queries, accepts finished use cases | Change approved work except through a change request |
| AI assistant | Drafts every artifact, raises queries, writes skeletons, tests and implementations, runs checks, writes history entries | Approve a gate, change a test to make it pass, edit an approved document without a change request, merge, deploy to production, reuse a number |

## 4. Gates

Before asking for a gate, the AI runs `tools/dio_knowledge.py gaps` and lists what it finds with the open queries (§18). A gate is passed when the developer says so in writing; the approval is recorded in that update's history entry.

| Gate | After | Developer checks |
| --- | --- | --- |
| G1 | Requirements | Each REQ is one testable statement with a source and priority; security level chosen |
| G2 | User stories | Every approved REQ is covered by at least one story |
| G3 | Use cases | Every story maps to a use case with main, alternate and error flows |
| G4 | Class diagram (design freeze) | Data design, threat models, sequence and class diagrams agree; every class, relation and method traces to its source; every class not from a sequence diagram has the developer's justification |
| G5 | Skeleton and tests | Infrastructure builds and runs the test suite; tests cover each method's normal case and error flows, and all fail |
| G6 | Implementation | The use case's tests and the full suite pass; scans clean; docs match code |
| G7 | Release | Staging verified, restore tested, evidence pack complete |

## 5. ID scheme

IDs are never reused or renumbered once they land on the main branch.

| Artifact | ID | Lives in |
| --- | --- | --- |
| Requirement | REQ-001 | docs/requirements.md |
| Query | Q-001 | docs/queries.md |
| User story | US-001 | docs/user-stories.md |
| Use case | UC-001 | docs/use-cases.md |
| Decision (DevOps) | ADR-001 | docs/decisions.md |
| Data entity | snake_case name | docs/data-design.md |
| Sequence diagram | UC-001.md | docs/sequence/ |
| Change request | CR-001 | docs/change-requests.md |
| Bug | BUG-001 | docs/bugs.md |
| Incident | INC-001 | docs/security/incidents.md |
| Commit | #1, #2, ... across the whole repo | git history |
| Document update | U-001, U-002, ... | docs/HISTORY.md |
| Release | v1.0.0 (semantic version) | git tag, docs/releases.md |

## 6. Phase 1: Requirements

Gathered from stakeholders and existing documents into `docs/requirements.md`, one testable statement per ID.

| Field | Rule |
| --- | --- |
| ID | REQ-001 |
| Title | A few words |
| Statement | "The system shall ...", one behaviour only |
| Type | Functional, Security, or non-functional (performance, availability, cost, operability) |
| Priority | Must, Should, Could, Won't (MoSCoW) |
| Source | Stakeholder or document and page |
| Acceptance criterion | How we will know it is met; non-functional ones carry a number and unit |
| Status | Draft, Open query, Approved, Changed, Retired |

- Vague words ("fast", "secure", "easy") are not allowed; they become queries.
- A REQ with an open query cannot be used by a story.
- Retired REQs stay in the file so their IDs are never reused.
- **G1:** commit `#N [DESIGN] Approve requirements` with a history entry.

## 7. Phase 2: Queries

Every ambiguity, gap or conflict becomes a numbered query, never an assumption. `docs/queries.md` is append-only.

Fields: ID, raised (date, by whom), about (REQ IDs), question with options, answer word for word, answered by and date, outcome (REQ added / changed / retired / no change).

- Queries can be raised in any phase. A query after G1 that changes an approved REQ becomes a change request.
- An answer is applied to `requirements.md` in the same commit that records it.
- Open queries are listed at every gate.

## 8. Phase 3: User stories

`docs/user-stories.md`. Format: *As a <role>, I want <goal>, so that <benefit>.*

Fields: ID, story, covers (REQ IDs), acceptance criteria as Given/When/Then numbered AC-1..., priority, estimate (S/M/L).

- Every approved REQ is covered by at least one story; a story with no REQ is not allowed.
- INVEST: independent, negotiable, valuable, estimable, small, testable. Large stories are split before G2.
- **G2:** commit `#N [DESIGN] Approve user stories`.

## 9. Phase 4: Use cases

`docs/use-cases.md`, with a Mermaid use case diagram at the top.

Fields: ID and name, primary and secondary actors (people or external systems), covers (US and REQ IDs), preconditions, trigger, main flow (numbered steps), alternate flows A1..., error flows E1... (each naming the step, failure and response), postconditions, data touched.

- Every acceptance criterion maps to a main, alternate or error flow.
- Steps describe behaviour, not implementation.
- **G3:** commit `#N [DESIGN] Approve use cases`.

## 10. Phase 5: Data design

`docs/data-design.md`, built from the "data touched" of every use case.

1. **Entity diagram** in Mermaid `erDiagram`.
2. **Entity specs:** fields, types, nullability, keys, indexes, access policy, data classification (public / internal / confidential / PII).
3. **CRUD matrix:** use cases × entities, each cell C, R, U or D. An entity no use case touches is removed.
4. **Other stores** (vector collections, caches, queues, object storage): name, shape, which use cases read or write them.

- Every schema change is a migration whose message carries the commit number and use cases.
- Checked at G4 with the diagrams.

## 11. Phase 6: Sequence diagrams

One file per use case in `docs/sequence/`, named after it, in Mermaid `sequenceDiagram`. Sequence diagrams come **before** the class diagram because Phase 7 extracts most classes from their participants, and most methods and relations from their messages.

- Main flow first; each alternate and error flow is an `alt` or `opt` block labelled with its flow ID.
- Participants are layers and interfaces, not concrete classes.
- Each message is a numbered method call with parameters; each reply shows the return type or the error raised.
- A threat model (STRIDE) is written for every use case that touches data, authentication or payments, in `docs/security/threat-models/UC-xxx.md`.

## 12. Phase 7: Class diagram

`docs/class-diagram.md`, in Mermaid `classDiagram`. Extract first, then draw.

**Step 1: extract the classes** into the "Extracted classes" table. Start with the objects (participants) of every sequence diagram. Not every class appears there. The rest may come from any other source, and every class records its source.

| Source | Gives |
| --- | --- |
| Sequence diagrams | A participant called only by actors (router, CLI, scheduled job) becomes a class; any other participant becomes an interface; types of message parameters and replies become DTOs |
| Data design | Entities become data models |
| Module structure | Each interface gets an implementation and a factory |
| Any other reason | Whatever else the design needs, such as configuration, a shared helper or a base class. This list is open: the developer is not limited to these sources |

**Every class that does not come from a sequence diagram needs a justification:** a short text from the developer saying why the class is needed. The AI may propose a class and help word its justification, but it asks the developer for it and never fills it in on its own. One text may cover a group, such as all factories. A class without a justification is not drawn.

- An actor or a system outside the project is not a class. An outside system is reached through a client interface, which must itself be a participant.
- The same participant in several use cases is one class; its source lists all of them.

**Step 2: extract the relations** into the "Extracted relations" table, starting with the messages between those objects.

| Source | Relation | Mermaid |
| --- | --- | --- |
| Sequence diagrams: A sends B a message | A's class uses B's interface | `A --> IB` |
| Sequence diagrams: a message to B carries or returns type T | B's interface depends on T | `IB ..> T` |
| Data design: two entities are related | The same relation and multiplicity | `T "1" --> "*" U` |
| Module structure | An implementation realizes its interface; a factory creates it | `IB <\|.. B`, `BFactory ..> IB` |
| Any other reason | Relations of the other justified classes, and any inheritance, which is optional and needs its own justification because sequence diagrams do not show it | `Parent <\|-- Child` |

- Relations between modules point at interfaces, never at another module's implementation, so the classes stay loosely coupled.
- A class or relation with no source is not drawn. A gap in the sequence diagrams or data design is corrected there first, then extracted again.

**Step 3: draw the class diagram** from the two tables.

- Interfaces, implementations, the factory that creates each module, DTOs, data models, and any other justified class.
- Every method has its full signature: typed parameters, return type, errors raised.
- A trace table lists each method and the sequence steps it comes from. A method of a class that is not in any sequence diagram, such as a factory's `create`, names that class's source instead.
- A method with neither is removed; a sequence message with no method is added.
- **G4, design freeze:** data design, threat models, sequence and class diagrams approved together. After G4, changes to them are change requests.

## 12a. Phase 8: Skeleton and tests

Commits follow the order in §13: infrastructure, skeleton, tests, then use cases.

1. **Infrastructure:** the first commits after G4 set up what the code needs to build and run, and nothing else: repository setup, dependencies, CI, and environments (with their configuration, secret wiring and empty data stores). One commit per concern, `#N [INFRA] summary`.
   - They contain no business logic, no class or method from the class diagram and no tables; tables arrive as migrations with the use cases that need them.
   - The history entry names the REQ or data design entry each piece comes from.
   - Done when the project builds and an empty test suite runs locally and in CI.
2. **Skeleton:** one commit creates every interface, class, factory, DTO and model exactly as the class diagram shows. Every body raises "not implemented". Commit `#N [DESIGN] Skeleton from class diagram`.
3. **Tests,** before any body is filled in, one commit per use case, `#N [UC-001] Failing tests for <use case>`:
   - Unit: one test per method for the normal case and one per error flow it takes part in, named `test_<method>__<case>`. When two classes in the use case have a method of that name, put the class first: `test_<Class>_<method>__<case>`.
   - Use case: one test per main, alternate and error flow, scripted from the sequence diagram.
   - Every test is tagged with its use case so a use case's tests can be run alone.
   - Run them and confirm they fail; the failing count goes in the history entry.
4. **G5:** the developer approves the tests. After G5, a test changes only through a change request, or a bug in the test itself.

## 12b. Phase 9: Implement by use case

The developer picks one use case or a named bundle ("Auth bundle: UC-001, UC-002"). A bundle is planned together but delivered one use case after another, each with its own branch, commit and pull request.

1. Branch `uc/UC-001-short-name`.
2. Fill in only the methods that use case needs, following its sequence diagram. A method shared by several use cases is filled in under the first one that needs it; later commits list it as changed.
3. Run that use case's tests until they pass, then the full suite.
4. A test that seems wrong → stop, raise a bug or change request. Never edit a test to make it pass.
5. A design that proves wrong → stop, raise a change request. Never drift from the diagrams silently.
6. Commit by the update method, naming the use case, the methods filled and changed, and the tests that now pass (§13); open a pull request for G6.

## 12c. Phase 10: Review and release

**Review and merge (G6)**

- One pull request per use case, titled like its commit, with the commit's `Fills:`, `Changes:` and `Passes:` lines in its description. Set the repository's squash message to the pull request title and description so the lines reach main.
- CI runs: tests, lint, type check, migration check, `tools/dio_check.py`, `tools/dio_knowledge.py gaps`, SAST, dependency, image and secret scans.
- The developer reviews the diff against the diagrams, then squash-merges.

**Release (G7)**

- A semantic version tag on main; notes in `docs/releases.md` list the U entries and use cases since the last tag.
- Staging first; production only on the developer's go.
- A failed release is rolled back to the previous tag; the cause is raised as a bug.

## 13. Update method

Every change, docs or implementation, is one update: one commit with one running commit number and one new history entry with one new update number.

1. **Take the next numbers.** Commit number = highest `#N` on main + 1. Update number = top U number in `docs/HISTORY.md` + 1.
2. **Make the change.** If the implementation changes a use case, diagram or entity, update that document in the same change.
3. **Write the history entry** at the top of `docs/HISTORY.md`.
4. **Commit** `#N [IDs] summary`. IDs follow the commit order below, plus any CR / BUG / INC ID: `#27 [UC-004, CR-002] Add date filter to search`.
5. **Finish checks:** docs match implementation, all tests pass, commit message has number and IDs (and its `Fills:`, `Changes:` and `Passes:` lines when it names a use case), history has the new entry with that commit number, `tools/dio_check.py` passes, `tools/dio_knowledge.py gaps` shows no new gap.

**Commit order**

| Order | Commits | IDs | The commit says |
| --- | --- | --- | --- |
| 1 | Design, Phases 1 to 7 | `[DESIGN]` | What was drafted or approved |
| 2 | Infrastructure | `[INFRA]` | What was set up |
| 3 | Skeleton, one commit | `[DESIGN]` | Skeleton from class diagram |
| 4 | Failing tests | `[UC-001]` | Use case tested; no methods filled, no tests passing |
| 5 | Implementation | `[UC-001]` | Use case served, methods filled, methods changed, tests now passing |
| 6 | Later changes and fixes | `[UC-001, CR-001]`, `[UC-001, BUG-001]` | The same as implementation |

After the skeleton, every commit names its use case: exactly one, except that a change request, bug or incident commit names every use case it affects, and a release commit, which touches no method, names every use case in the release. The message body has three lines; methods are written as in the class diagram without parameters, and an empty line says `none`:

```text
#31 [UC-004] Implement document search

Fills: ISearchService.search, ISearchRepository.find
Changes: IDocumentRepository.get
Passes: test_search__normal, test_search__no_results
```

- **Fills:** methods whose "not implemented" body is replaced for the first time.
- **Changes:** methods that already had a body and are edited, including a shared method first filled in under another use case.
- **Passes:** the use case's tests that pass now and did not before, or `all` when every one of them passes. The history entry gives the suite's failing count before and after, so the count from Phase 8 falls to zero.
- Filling in a body is normal work. Changing a signature after G4, or a test after G5, needs a change request (or a bug, when the test itself is wrong).
- Infrastructure that has to change after the skeleton goes through a change request and names the use cases that need it.
- `tools/dio_check.py` requires the three lines on every commit that names a use case, allows several use cases only in the exceptions above and, once a commit has filled or changed a method, rejects commits that name no use case.

Numbering rules:

- Numbers are final when the commit lands on main. A branch that rebases behind another renumbers its commit and history entry before merging.
- Pull requests are squash-merged, so one update equals one commit on main.
- A revert is a new update with a new number; old numbers are never reused or edited.

History entry format:

```markdown
## U-012 · 2027-01-08 · Commit #27

**Use cases:** UC-004 · **Also:** CR-002 · **Gate:** G6 approved by <developer>

**Why:** Stakeholders asked to filter search results by date (CR-002).

**Changed**
- Docs: use-cases.md (UC-004 A3), sequence/UC-004.md, class-diagram.md, data-design.md
- Classes and methods: filled none; changed ISearchService.search(query, filters: SearchFilters) -> SearchResult
- Data: migration #27 adds index on documents.uploaded_at
- Tests: added test_search__date_filter, test_search__invalid_range; 2 failed before, 148 pass after
```

## 14. Change request method

Any change to approved work starts as a change request in `docs/change-requests.md` and flows down from the highest artifact it touches.

Fields: ID, raised (date, who, why), type (new requirement / changed requirement / design change / removal), impact (every REQ, US, UC, entity, diagram, method and test touched), risk and effort, decision by the developer with date, delivered in (commits and U numbers).

1. Anyone raises the CR; the AI drafts the impact analysis, starting from `tools/dio_knowledge.py impact <ID>` for each item the change touches (§18) and adding what the links cannot show.
2. The developer approves, rejects or defers it. Rejected and deferred CRs stay in the file.
3. If approved, walk down: REQ (and query if needed) → US → UC → data design → sequence → class diagram → skeleton signatures.
4. Tests are added or changed first and seen failing; the developer approves them.
5. Implementation is updated until all tests pass.
6. Each commit names the CR and use cases, with its own history entry.

## 15. Bug method

`docs/bugs.md`, BUG-001: date, reporter, use case, steps to reproduce, expected, actual, cause, fix commits.

1. Reproduce as a new failing test tagged with its use case.
2. Classify. **Implementation bug** (code differs from design) → fix code only. **Design bug** (use case or diagram is wrong) → change request.
3. If an existing test was wrong, the developer approves the test change and the history entry says why.
4. Fix until all tests pass; commit `#N [UC-003, BUG-005] ...`.

## 16. Security and assurance controls

DIO adopts 15 controls drawn from ISO/IEC 27001:2022 Annex A and the SOC 2 Trust Services Criteria, checked against OWASP ASVS 5.0 and NIST SSDF (SP 800-218).

**What can be claimed.** These controls make a project *audit-ready*, not *certified*. ISO 27001 certification needs an accredited body to audit a whole information security management system. A SOC 2 report needs an independent CPA firm's attestation (Type I at a point in time, Type II over 3 to 12 months). Until then, say: "built under the Developer is Owner assured lifecycle, aligned with ISO 27001 Annex A and SOC 2, evidence pack available."

| # | Control | ISO 27001:2022 | SOC 2 | Where | Evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Security requirements from OWASP ASVS (Level 2 by default), as REQ type Security | 8.26 | CC3.2, CC5.2 | Phase 1, G1 | docs/security/asvs-map.md |
| 2 | STRIDE threat model per use case touching data, auth or payments | 8.27 | CC3.2 | Phase 6, G4 | docs/security/threat-models/ |
| 3 | Data classification, PII marked, encryption in transit and at rest, access policies | 5.12, 5.34, 8.24 | CC6.1, CC6.7, C1.1 | Phase 5, G4 | data-design.md |
| 4 | Secure coding standard, SAST and type checks in CI | 8.28 | CC8.1 | Phase 9, G6 | CI report |
| 5 | Security tests for every security REQ; DAST on staging | 8.29 | CC7.1 | Phases 8 and 10 | Test and DAST reports |
| 6 | Dependency and image scanning, SBOM, automated dependency updates | 8.8 | CC7.1, CC6.8 | Every PR, G6 | SBOM, scan reports |
| 7 | No secrets in the repo: secret scanning in CI, secrets only in env or a secret store | 5.17, 8.24 | CC6.1 | Every commit | Secret scan report |
| 8 | Change management: update method, reviewed PRs, protected main | 8.32 | CC8.1 | Every change | HISTORY.md, PRs |
| 9 | Separate dev, staging, production; no production data in tests | 8.31, 8.33 | CC8.1 | Phase 10 | Environment register |
| 10 | Access control: MFA, least privilege, quarterly access review | 5.15, 8.2, 8.4, 8.5 | CC6.1–CC6.3 | Ongoing, G7 | Access review record |
| 11 | Logging and monitoring: audit log for auth and admin actions, alerts | 8.15, 8.16 | CC7.2 | Phases 6 and 9 | Log and alert config |
| 12 | Backups and tested restore | 8.13 | A1.2 | Before each release | Restore test record |
| 13 | Incident response: runbook, incident log, each incident ends in a BUG or CR | 5.24–5.27 | CC7.3–CC7.5 | Ongoing | docs/security/incidents.md |
| 14 | Supplier and AI tool register; all AI-written work reviewed by the developer | 5.19–5.23 | CC9.2 | Phase 1, G7 | docs/security/suppliers.md |
| 15 | Penetration test before first production release, then yearly | 8.8, 8.29 | CC4.1 | G7 | Pen test report |

**Security in the gates**

- **G1:** ASVS level chosen; security REQs approved.
- **G4:** threat models and data classification approved.
- **G6:** no open critical or high finding from SAST, dependency, image or secret scans, unless recorded in `docs/security/risk-register.md` with an expiry date.
- **G7:** DAST clean on staging, restore test passed, evidence pack complete.

**Standards map.** [STANDARDS.md](STANDARDS.md) shows what DIO takes from ISO 27001, SOC 2, OWASP ASVS, Top 10 and SAMM, NIST SSDF, SLSA, SBOM and OpenSSF Scorecard, ISO 42001 and DORA, and where each control lives. Each project tracks its status in `docs/security/compliance-matrix.md`.

**Evidence pack** per release in `docs/evidence/<version>/`: traceability matrix, test report with coverage, scan reports, SBOM, threat models, access review, restore test, pen test when due, and the HISTORY entries in the release.

Sources: [ISO 27001:2022 Annex A 8.25](https://www.isms.online/iso-27001/annex-a-2022/8-25-secure-development-life-cycle-2022/), [Annex A 8.28](https://advisera.com/iso27001/control-8-28-secure-coding/), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/), [What's new in ASVS 5.0](https://softwaremill.com/whats-new-in-asvs-5-0/), [NIST SP 800-218 SSDF](https://csrc.nist.gov/pubs/sp/800/218/final).

## 17. The docs folder

```text
docs/
  requirements.md       REQ-xxx
  queries.md            Q-xxx (append-only)
  user-stories.md       US-xxx
  use-cases.md          UC-xxx + use case diagram
  data-design.md        entity diagram, specs, CRUD matrix, other stores
  sequence/UC-xxx.md    one per use case
  class-diagram.md      extracted classes and relations, diagram, method trace table
  traceability.md       REQ to commit matrix
  change-requests.md    CR-xxx
  bugs.md               BUG-xxx
  releases.md           release notes
  sketchnotes/UC-xxx.svg  optional one-page drawings, approved by the developer (§18)
  HISTORY.md            U-xxx, newest first
  security/             asvs-map, threat-models/, risk-register, suppliers, incidents, compliance-matrix
  evidence/<version>/   evidence pack per release
.dio/                   generated project knowledge, ignored by git (§18)
```

A DevOps project has `discovery.md`, `scenarios.md`, `decisions.md` (ADR-xxx), `architecture.md`, `monitoring.md`, `module-design.md`, `runbooks.md` and `security/measures.md` in place of `user-stories.md`, `use-cases.md`, `data-design.md` and `class-diagram.md`, and `sequence/` only for scenarios whose order is strict. Their templates are in [templates/devops/docs/](templates/devops/docs/). A project with both keeps all of them.

**Traceability matrix** (`docs/traceability.md`), updated in every commit that changes a link. A blank cell is a gap to close before the next gate.

| REQ | US | UC | Entities | Sequence | Methods | Tests | Commits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REQ-004 | US-007 | UC-003 | documents, search_history | UC-003.md | ISearchService.search | test_search__normal | #18, #22 |

List method and test names in full, separated by commas: §18 reads the matrix to know which tests belong to which use case.

## 18. Project knowledge

Everything in a DIO project is already connected by its IDs, tables and commit messages. `tools/dio_knowledge.py` reads them and builds one SQLite file, `.dio/knowledge.db`, with every item, the links between items and a full-text index, so a project can be searched and questioned as a whole. It needs only Python, `tools/dio_check.py` and, for `view`, `tools/dio_view.html`.

| Command | Answers | Use it |
| --- | --- | --- |
| `search <words>` | Which sections and commits mention this? | Before drafting anything, to find what already exists |
| `impact <item>` | What may a change to this requirement, use case, entity, class, method or test affect? | When drafting a change request, and before editing a method that several use cases share |
| `gaps` | What is missing or does not match? | Before asking for a gate, in the finish checks and in CI |
| `map [item]` | How does this hang together, from requirement to use case, step, method, test and commit? | When joining a project, or before reviewing a gate |
| `cards` | What do the approved documents say? Questions and answers, `--csv` for apps such as Anki | To learn a project or refresh it before a review |
| `sketchnote` | Which one-page drawings are there, and are they approved and up to date? | After drawing one, and when a document it shows has changed |
| `view` | All of the above as one offline page, `.dio/knowledge.html` | When you would rather click than type commands |
| `build` | How many items of each kind are there? | When another tool wants to read the database |

- **The documents stay the source of truth.** The database is rebuilt on every run, is ignored by git and is never edited. A wrong answer is corrected in the document it came from.
- **Gaps are a warning.** Each gap is closed, or named to the developer when asking for the gate. A project that wants gaps to block a merge adds `--strict` in CI.
- **Later phases are not gaps.** An artifact is reported as missing only once its phase has begun.
- **The tool does not guess.** A table row it cannot read, or a test name that fits two methods, is reported as a gap with its file and line.
- **DevOps projects.** Modules and their resources take the place of classes and methods. A decision the developer has not made, a security measure without a check, an alert without an owner or runbook, a requirement that nothing answers, a system diagram that is missing, still an example or without its state, and a scenario with a strict order but no sequence diagram are gaps too.
- **An impact list is a start, not the analysis.** It shows recorded links only; the AI and the developer add what the links cannot show.
- **Mind maps and flashcards repeat approved facts.** They are generated, never written by the AI, so they need no approval of their own. A card whose fact has changed is asked again.
- **Sketchnotes are drawn, so they are approved.** See below.
- **Confidentiality.** The database copies the documents, including risks and threat models; the offline page leaves out `docs/security/` unless `--include-security` is given. Handle both like the repository and never publish them.

Links come from the "Covers" and "Data touched" lines, the CRUD matrix, sequence diagram messages, the extracted classes, extracted relations and method trace tables, the traceability matrix, and the commit IDs with their `Fills:`, `Changes:` and `Passes:` lines.

**Sketchnotes** (`docs/sketchnotes/UC-xxx.svg`) are one-page drawings of a use case, for people who would rather look than read. They are optional.

1. The AI draws one when the developer asks, showing only what the approved documents say, and records what it was drawn from with `sketchnote <file> --from <documents>`.
2. The developer checks it against the documents and approves it in writing. Only then does the AI record it with `sketchnote <file> --approved-by <developer>`. The approval goes in that update's history entry.
3. The drawing keeps a fingerprint of its sources and of itself. When a source changes, or the drawing is edited, it is a gap until it is redrawn or checked, recorded again and approved again.

A sketchnote is never evidence and never a source for design: when it and a document differ, the document is right.
