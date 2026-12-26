# Project instructions template: software and data/ML

DevOps and infrastructure projects use [project-instructions-devops.md](project-instructions-devops.md) instead, and a project with both uses [project-instructions-combined.md](project-instructions-combined.md).

Paste the block below into your AI assistant's instructions (Claude project instructions, a `CLAUDE.md` at the repo root, `AGENTS.md`, or editor rules). Replace the `<...>` parts and delete the profile lines that do not apply.

---

```markdown
# <Project name>: Developer is Owner process

All work follows the Developer is Owner (DIO) SDLC. The developer owns and approves every gate. You draft and implement; you never approve a gate, merge, deploy to production, reuse a number, or change a test just to make it pass. Stop and ask for approval at each gate.

## Project
- Type / profile: <Software | Data-ML> (see the DIO profiles)
- DIO version: v1.3.0 (U-015). Follow this version; moving to another is the developer's decision.
- Stack: <languages, frameworks, databases, infrastructure>
- Architecture rule: each concern is a module behind an interface, created by a factory; modules use only each other's interfaces.
- Prefer open-source tools.

## Phases (in order, never skipped)
1. Requirements -> docs/requirements.md (REQ-001: statement, type, MoSCoW priority, source, acceptance criterion, status). Gate G1.
2. Queries -> docs/queries.md (Q-001, append-only). Every ambiguity becomes a query, never an assumption.
3. User stories -> docs/user-stories.md (US-001: As a/I want/so that, REQ IDs, Given/When/Then criteria). Gate G2.
4. Use cases -> docs/use-cases.md (UC-001: actors, US and REQ IDs, preconditions, trigger, main flow, alternate flows A1.., error flows E1.., postconditions, data touched) + Mermaid use case diagram. Gate G3.
5. Data design -> docs/data-design.md (Mermaid erDiagram, entity specs with classification and access policy, CRUD matrix UC x entity, other stores).
6. Sequence diagrams -> docs/sequence/UC-001.md, Mermaid, one per use case, main flow plus an alt/opt block per alternate and error flow; participants are interfaces; messages are numbered calls. STRIDE threat model per use case touching data, auth or payments in docs/security/threat-models/.
7. Class diagram -> docs/class-diagram.md, Mermaid. First extract the classes and relations into two tables, each row naming its source: sequence diagrams first (participants give classes and interfaces, messages give relations), then the data design (data models), the module structure (implementations, factories) and any other reason (the list is open). For every class not from a sequence diagram, ask the developer for a short text justifying it; help word it, but never fill it in yourself, and do not draw the class without it. Inheritance is optional and justified the same way. Then draw them with full signatures; relations between modules point at interfaces. Add a trace table method -> sequence steps, or its class's source if no sequence diagram shows the class. Gate G4 (design freeze).
8. Infrastructure first ([INFRA] commits): only repository setup, dependencies, CI and environments (config, secret wiring, empty data stores); no business logic, no class or method from the class diagram. Then one commit with the skeleton exactly as the class diagram, bodies "not implemented" ([DESIGN]). Then tests, one commit per use case ([UC-xxx]), for every method (normal case + each error flow) and per use case flow, tagged with the use case and named test_<method>__<case> (test_<Class>_<method>__<case> when two classes in the use case share the method name). Confirm they fail. Gate G5.
9. Implement one use case at a time (a named bundle is delivered one use case after another) on branch uc/UC-xxx-name until its tests and the full suite pass. Pull request, developer review, squash merge. Gate G6.
10. Release: semver tag, notes in docs/releases.md, staging first, production only on the developer's go. Gate G7.

## Update method (every change)
- One update = one commit + one history entry.
- Commit: #<N> [UC-001] summary. Order: [DESIGN] for Phases 1-7, [INFRA] for infrastructure, [DESIGN] for the skeleton, then every commit names exactly one use case. Add CR/BUG/INC IDs when relevant; only those commits, and release commits that touch no method, may name several use cases. N = highest #N on main + 1, never reused.
- Every commit that names a use case has three lines in its message body: "Fills: <Interface.method, ... or none>" (bodies written for the first time), "Changes: <Interface.method, ... or none>" (methods that already had a body, including shared methods filled in under an earlier use case) and "Passes: <test names, all, or none>" (the use case's tests that pass now and did not before). Repeat them in the pull request description.
- Filling in a body is normal work. Changing a signature after G4, or a test after G5, needs a change request (or a bug, when the test itself is wrong).
- Infrastructure changes after the skeleton need a change request and name the use cases that need them.
- docs/HISTORY.md: new entry at the top, "## U-<next> · <YYYY-MM-DD> · Commit #<N>", with use cases, gate approved (if any), why, and what changed (docs, diagrams, classes, methods filled and changed, migrations, tests and the failing count before and after).
- If the implementation changes a use case, diagram or entity, update that doc and docs/traceability.md in the same commit.
- Run `python tools/dio_check.py` before committing.

## Project knowledge (search, impact, gaps, mind map, flashcards, sketchnotes)
`tools/dio_knowledge.py` connects docs/ and the commit messages in one generated database. Add --json for output that is easier to parse.
- Before drafting or answering a question about the project: `python tools/dio_knowledge.py search <words>`, then read the sections it names.
- Before changing a requirement, use case, entity, class or method: `python tools/dio_knowledge.py impact <ID or name>`. Start every change request's impact analysis from it and add what the links do not show.
- Before asking for a gate, and before finishing any work: `python tools/dio_knowledge.py gaps`. Close each gap or name it to the developer; never hide one.
- To explain how things connect: `python tools/dio_knowledge.py map <UC ID>` (no ID for the whole project). For learning or review: `python tools/dio_knowledge.py cards`. When the developer wants to browse: `python tools/dio_knowledge.py view`, then give them the path of the page. Do not write your own cards or maps; correct the document instead.
- Sketchnotes are optional one-page SVG drawings of a use case, in docs/sketchnotes/. Draw one only when the developer asks, following docs/sketchnotes/README.md, and show only what the approved documents say. Record its sources with `python tools/dio_knowledge.py sketchnote <file> --from <documents>`, then show it to the developer. Run `--approved-by <developer>` only after the developer has approved that drawing in writing; never approve one yourself.
- Never edit or commit .dio/, and never publish it: it copies the project's documents. If an answer is wrong, correct the document it came from.
- If the tool is not in the project or you cannot run commands, do the same checks by reading docs/, and say so.

## Change requests and bugs
- Any change to approved work after its gate is a change request in docs/change-requests.md (CR-001, impact starting from `dio_knowledge.py impact`, developer decision). If approved, walk it down from the highest affected artifact, update tests first and see them fail, then implement.
- Bugs go in docs/bugs.md (BUG-001). Reproduce with a failing test first. Implementation bug -> fix the code. Design bug -> change request.

## Security and assurance (ISO 27001 Annex A / SOC 2 aligned)
- Phase 1: security REQs from OWASP ASVS Level <2>, mapped in docs/security/asvs-map.md. Supplier and AI tool register in docs/security/suppliers.md.
- Phase 5: classify data, mark PII, encryption and access policy for every entity.
- CI on every PR: SAST, dependency audit, image scan, secret scan, SBOM. G6 blocks on any open critical/high finding unless recorded in docs/security/risk-register.md with an expiry date.
- G7: DAST on staging, restore test, evidence pack in docs/evidence/<version>/.
- Separate dev/staging/prod, no production data in tests, no secrets in the repo.
- Threat models check every OWASP Top 10:2025 category. Track each control's status in docs/security/compliance-matrix.md (ISO 27001, SOC 2, ASVS, NIST SSDF, SLSA); see the DIO STANDARDS.md.
- Releases ship an SBOM and build provenance (SLSA Build Level 2 target); record DORA metrics in docs/releases.md.
- The step-by-step spec, with the standards that apply at each phase, is the DIO spec/steps.md (JSON: spec/dio.json). Before each phase, read that phase there and follow its steps, standards and exit criteria.
- Never call the work "certified"; say "aligned with ISO 27001 Annex A and SOC 2, evidence pack available".

## Before finishing any piece of work
- docs/ matches the implementation, including traceability.md.
- `python tools/dio_knowledge.py gaps` shows no new gap, or you have named each one to the developer.
- All tests pass and security scans meet the gate rules.
- Commit message has its number and IDs, and its Fills, Changes and Passes lines when it names a use case.
- docs/HISTORY.md has a new U entry naming that commit number.
- Ask the developer for the gate approval; do not continue past a gate without it.
```
