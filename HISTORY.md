# Update history

This repo follows its own rules: every commit is `#<N> [IDs] summary` and adds one entry here, newest first.

## U-006 · 2026-12-22 · Commit #6

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** The developer asked that classes be extracted from the objects of the sequence diagrams, and relations with the help of the sequence diagrams, before the class diagram is drawn, and decided that classes may also come from any other source, as long as the developer writes a justification for each class that is not from a sequence diagram. The developer also asked for the version in the document to be updated.

**Changed**
- Handbook: SDLC.md §12 (Phase 7) now has three steps: extract the classes, extract the relations, draw the diagram. Sequence diagrams come first; the rest may come from the data design, the module structure or any other reason. Every class and relation records its source, and every class not from a sequence diagram needs the developer's written justification. Relations between modules point at interfaces; inheritance is optional and justified the same way. §4 (G4), §11 and §17 match.
- Rule fixed: a method of a class that is in no sequence diagram, such as a factory's create, traces to that class's source. Before, the rule "no sequence step, remove it" removed the factory methods the same section requires.
- Spec: dio.json P7 goal, steps and exit criteria, and the G4 checks; steps.md regenerated.
- Templates: class-diagram.md has "Extracted classes" and "Extracted relations" tables and a complete example matching the sequence template; the sequence template's first message has a typed parameter; project-instructions.md describes the extraction, so the prompt builder does too.
- Profiles: what extraction means for software, DevOps and data/ML.
- Site: description of the class diagram template.
- Standards: STANDARDS.md checked, no change needed (8.27 and PW.2 still map to G4 and the class diagram).
- Version: SDLC.md, dio.json and steps.md now show DIO's version at the top, which is the newest update number and date; README.md explains it.
- Tests: no existing test changed; added test_version_matches_newest_history_entry; 33 Python tests and 8 prompt builder tests pass.

## U-005 · 2026-12-22 · Commit #5

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** Let any AI model read DIO step by step, with the standards that apply at each step, without having to interpret the long handbook.

**Changed**
- Spec: new spec/dio.json, the machine-readable DIO: rules, roles, ID scheme, phases P1 to P10 (goal, inputs, steps, outputs with templates, standards per step, exit criteria, gate), gates G1 to G7, update, change request and bug methods, and a standards catalog.
- Spec: new spec/steps.md, a plain step-by-step playbook generated from dio.json by the new tools/build_steps.py (never edited by hand).
- Site: new llms.txt at the root pointing models to the spec; new Steps page in the menu and on the home page.
- Templates: project-instructions.md tells the assistant to follow spec/steps.md phase by phase.
- CI: checks that dio.json is valid (known standards, gates, existing templates, phase order) and that steps.md is up to date.
- Docs: README.md lists the new files.
- Tests: 9 new spec tests; 32 Python tests and 8 prompt builder tests pass.

## U-004 · 2026-12-22 · Commit #4

**Use cases:** DESIGN · **Also:** BUG-001 · **Gate:** none (on develop for review before main)

**Why:** BUG-001: on Vercel the home page was empty and showed "README.md: 404". Vercel's static hosting never serves a root README.md (it is on the STATIC_EXCLUDED_FILES list in Vercel's static builder), and the home page was rendered from that file. An implementation bug in the site, not in the SDLC content.

**Changed**
- Site: assets/app.js builds the home page itself (intro, cards, how to adopt) instead of fetching README.md; links to README.md now open the home page.
- Docs: BUGS.md records BUG-001.
- Tests: 8 prompt builder tests and 23 checker tests pass; home, handbook, profiles, standards, templates and prompt pages checked in headless Chrome with README.md unavailable.

## U-003 · 2026-12-22 · Commit #3

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** Show which established standards DIO draws on and exactly where each control lives, so clients and auditors can see the project is built to professional security practice.

**Changed**
- Docs: new STANDARDS.md mapping ISO/IEC 27001:2022 Annex A, SOC 2, OWASP ASVS 5.0, OWASP Top 10:2025, OWASP SAMM, NIST SSDF, SLSA, SBOM and OpenSSF Scorecard, ISO/IEC 42001 and DORA/ITIL to DIO gates, artifacts and evidence. SDLC.md §16 and §17 and README.md link to it.
- Templates: new docs/security/compliance-matrix.md; risk-register.md becomes a full risk register (likelihood, impact, treatment, review date); releases.md adds SBOM, provenance and DORA metrics; evidence pack adds provenance, compliance matrix and SAMM score; project-instructions.md adds Top 10, compliance matrix, SBOM, provenance and DORA lines.
- Site: Standards page in the menu and on the home page; compliance matrix in Templates.
- Tests: 8 prompt builder tests and 23 checker tests pass.

## U-002 · 2026-12-21 · Commit #2

**Use cases:** DESIGN · **Also:** none · **Gate:** none

**Why:** Make Developer is Owner readable as a website deployed on Vercel from main, with a prompt builder that produces a ready project prompt for any project type.

**Changed**
- Site: index.html, assets/style.css, assets/app.js (renders README, SDLC.md, profiles and templates from the repo's Markdown; Mermaid diagrams; table of contents), vercel.json (static, no build, security headers).
- Prompt builder: assets/prompt.js builds the prompt from templates/project-instructions.md and profiles/README.md (project name, one or more profiles, stack, extra rules, ASVS level, security on or off); copy and download as CLAUDE.md.
- Vendored: assets/vendor/marked-12.0.2.min.js, assets/vendor/purify-3.5.2.min.js (pinned, no CDN at runtime; Mermaid loads from jsDelivr and falls back to code blocks).
- Tests: assets/tests/prompt.test.mjs, 8 tests, all passing; CI runs them. The 23 checker tests still pass.
- Docs: README.md gains a Website section.

## U-001 · 2026-12-21 · Commit #1

**Use cases:** DESIGN · **Also:** none · **Gate:** none

**Why:** Publish Developer is Owner as a standalone, project-agnostic SDLC that can be reused in any project, first defined for HearSeek 2.0.

**Changed**
- Docs: README.md, SDLC.md (principles, roles, 7 gates, 10 phases, update method, change request and bug methods, 15 security controls aligned with ISO 27001 Annex A and SOC 2, docs folder, traceability).
- Profiles: software, DevOps/infrastructure, data/ML.
- Templates: project instructions for AI assistants, the full docs/ folder, PR template, CI workflow with DIO and security checks.
- Tools: tools/dio_check.py checks commit message format, numbering against base, and HISTORY entries; 23 tests in tools/tests, all passing.
