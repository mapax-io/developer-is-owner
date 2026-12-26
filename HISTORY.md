# Update history

This repo follows its own rules: every commit is `#<N> [IDs] summary` and adds one entry here, newest first.

## U-015 · 2026-12-26 · Commit #15

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** The developer found the DevOps template not good enough, and sent suggestions made while drawing a real DevOps project. The template had one example picture of four boxes and asked for a sequence diagram per scenario, so it led to drawings of calls between modules instead of drawings of the system.

**Changed**
- Templates: starters for nine diagrams, each next to the tables it belongs to: current system, cloud and network, platform, data and backups, failover and recovery, access and trust boundaries, monitoring and alerts, release pipeline, module dependencies. Each can be marked not needed with a reason the developer agreed to, and says in its title whether it shows today, a proposal or what is built.
- Spec: devops.json asks for these diagrams in steps 1, 4, 5, 6 and 7. The developer approves them at G3 and G4, and a commit that changes what one shows updates it. Sequence diagrams are only for scenarios whose order is strict. A module may come from a diagram, decision, scenario, measure or monitoring; any other still needs the developer's justification.
- Prompts: the DevOps and combined prompts have a section on diagrams, so the website and the Claude connector build it in. In a project with both, use cases keep their sequence diagrams.
- Tools: dio_knowledge.py reports a system diagram that is missing, still the example or without its state, and a strict scenario without a sequence diagram. It no longer asks for one for every scenario, and links a resource to its scenario without one. Documents without the new headings get no new gaps.
- Profiles: devops.md lists the diagrams and the question each answers. Fixed: its list of files to delete, and the one on the Templates page, left out the software example sequence/UC-000-template.md.
- Handbook: SDLC.md §2, §17 and §18, for DevOps projects only. Standards: checked, no change needed; the diagrams are evidence in the documents already listed.
- Release: v1.3.0, because v1.2.0 is already on main. A project on v1.2.0 can move without changing anything.
- Tests: added 16 Python tests; the sample DevOps project now has diagrams and a scenario without a sequence diagram. 175 Python tests and 36 website and connector tests pass. Every template diagram was rendered with Mermaid 11, and the templates, profile, playbook and prompt pages were checked in headless Chromium at desktop and phone width.

## U-014 · 2026-12-25 · Commit #14

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** The developer asked for an MCP server that can be added to Claude, so that Claude asks basic questions about a project and creates a prompt specific to it, instead of the person filling in the website's form.

**Changed**
- Connector: new MCP server at /mcp (connector/server.mjs, served by the Vercel function api/mcp.mjs), with two tools, get_project_questions and create_project_prompt, and a menu entry, new_project. It needs no sign-in, saves nothing and logs no answers. It supports the 2025 and 2026-07-28 protocol versions through the official MCP SDK.
- Spec: new questions.json, the one list of questions. The website form has the same ones, and a test compares them.
- Prompt: assets/prompt.js can add what the project is for, who uses it and what it must do, marked as an outline that is not approved. Without them the prompts are the same as before, apart from the update number. The developer's own text is now inserted literally: "$&" in a name or stack was expanded, and "phase 2" in the combined prompt's answers was renamed "phase S2".
- Site: new page Use with Claude, made from CONNECTOR.md, linked from the menu, the home page and the prompt builder, and searchable. The prompt builder has the three new fields, all optional.
- Packages: the repo now has a package.json and lock file, for the connector only: @modelcontextprotocol/server 2.6.0 and zod 4.6.7, pinned. The website still needs no build. CI installs them, audits them and runs the connector's tests.
- Release: part of v1.2.0. README.md, llms.txt and RELEASES.md match. Handbook rules, standards and profiles checked, no change needed.
- Tests: added 2 website tests and 10 connector tests, which call the function over HTTP with the official MCP client. 159 Python tests and 36 website and connector tests pass. The new page, the home page and the form were checked in headless Chromium at desktop and phone width.

## U-013 · 2026-12-25 · Commit #13

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** The developer asked for real support for DevOps projects, with discovery, solution architecture, environments, security, monitoring and reporting, then for a separate DevOps prompt, and for both prompts combined when a project has both. Until now a DevOps project got the software phases in other words, and its prompt asked for class diagrams, factories and DTOs.

**Changed**
- Spec: new devops.json with the ten DevOps steps, their gates, IDs, rules and methods; it takes the rest from dio.json. build_steps.py makes devops-steps.md from it.
- Prompt: new project-instructions-devops.md, used on its own. project-instructions.md is now for software and data/ML. New project-instructions-combined.md joins the two for a project with both: shared documents, numbering and gates.
- Site: the prompt builder has a separate DevOps page that asks for platform, hosting, environments, tools, security needs and reports, each optional. A third page builds the combined prompt. The software page no longer offers DevOps by itself. The DevOps playbook, templates and prompt are linked, searchable, and in the mind map and flashcards.
- Templates: new templates/devops/docs/ with discovery, scenarios, decisions, architecture, security measures, monitoring, module design, sequence diagram, runbooks and traceability. The pull request template has a line for the agreed plan.
- Security: the CI template used trivy-action 0.28.0, whose tag was hijacked in March 2026 (GHSA-69fq-xp46-6x23) and later deleted. It now uses v0.36.0, pinned by commit.
- Tools: dio_knowledge.py reads the DevOps documents and the new decision ID, ADR-001. It reports a decision not made, a measure without a check, an alert without an owner or runbook, a target without a goal, and a requirement nothing answers.
- Handbook: SDLC.md §2 has the DevOps steps, and §5, §17 and §18 the DevOps documents. Profiles: devops.md rewritten.
- Standards: STANDARDS.md shows where a DevOps project keeps its evidence. No standard was added or dropped.
- Release: v1.2.0, because the tag v1.1.0 already exists. RELEASES.md says that tag holds the files of v1.0.0.
- Tests: added a sample DevOps project, 24 Python tests and 7 website tests. Changed, because the prompts were split: the two-profile prompt test uses Software with Data-ML, and the version, link and command tests also cover the new files. 159 Python tests and 24 website tests pass. The three prompt pages, the playbook and the templates page were checked in headless Chromium at desktop and phone width.

## U-012 · 2026-12-22 · Commit #12

**Use cases:** DESIGN · **Also:** none · **Gate:** none (step 4 of the design approved on 2026-12-22; the sketchnote of the pipeline approved by Noaman Faisal Bin on 2026-12-22; on develop for review before main)

**Why:** The developer asked for sketchnotes, connected to everything else. This is the last of the 4 steps.

**Changed**
- Tools: dio_knowledge.py has the command sketchnote. It lists the one-page drawings in docs/sketchnotes/, records what each was drawn from, and records the developer's approval. A drawing that waits for approval, was edited after it, whose source changed, or that contains a script or remote content is a gap. The words in a drawing are searchable, and impact, the mind map and the offline page show it with its use case.
- Handbook: SDLC.md §18 has the sketchnote rules, and §17 the folder. A sketchnote is optional, approved by the developer, and never evidence.
- Spec: the knowledge method in dio.json; steps.md regenerated.
- Prompt: the assistant draws a sketchnote only when asked, and never records an approval the developer has not given in writing.
- Templates: new docs/sketchnotes/ with the rules and a blank drawing.
- Site: Explore has a Sketchnote tab, which shows only approved and current drawings. The first one is sketchnotes/dio-pipeline.svg, drawn from SDLC.md §2 to §4 and §13 to §15.
- Standards: STANDARDS.md, ISO/IEC 42001 human oversight now names sketchnotes. Profiles checked, no change needed.
- Release: part of v1.1.0. README.md and RELEASES.md match.
- Tests: the prompt builder test for the "Project knowledge" section changed, because its heading grew. Added 15 Python tests; 135 Python tests and 17 website tests pass. The pages were checked in headless Chromium.

## U-011 · 2026-12-22 · Commit #11

**Use cases:** DESIGN · **Also:** none · **Gate:** none (step 3 of the design approved on 2026-12-22; on develop for review before main)

**Why:** The developer asked for everything to be connected and searchable. This is step 3 of 4: the DIO website gets search, a mind map and flashcards for the handbook itself. Sketchnotes follow.

**Changed**
- Site: new Explore page, in the menu and on the home page, with three tabs. Search covers the handbook, steps, standards, profiles, templates and releases, and opens the section it finds. The mind map goes from phases to gates, documents and standards, and also shows the methods and roles. Flashcards are remembered in the reader's browser.
- Spec: new spec/knowledge.json holds the search text, map and cards. It is generated from dio.json and the Markdown pages by the new tools/build_knowledge.py, because the site has no build step. The history is not in it.
- CI: checks that knowledge.json is up to date, and runs all website tests.
- Release: v1.1.0, because v1.0.0 is already on main and this is a new, optional feature. RELEASES.md has its own entry for it.
- README.md: the Explore page and the generated file.
- Handbook, standards, profiles and prompt: only the version and update number change. Projects do not need the new script.
- Tests: no existing test changed. Added 6 Python tests and 7 website tests; 120 Python tests and 17 website tests pass. The page was checked in headless Chromium at desktop and phone width.

## U-010 · 2026-12-22 · Commit #10

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** The developer asked for DIO itself to have a version. Until now it showed only its newest update number, which does not say whether a project that follows DIO is affected. DIO now follows its own release rule (§12c): a semantic version, tagged on main. v1.0.0 is the proposed first number.

**Changed**
- Releases: new RELEASES.md with the rule for major, minor and patch, the steps of a release, and the notes for v1.0.0.
- Handbook: SDLC.md shows the release version and the update number at the top. Rule added: a project names the DIO version it follows, moves to a newer one by the update method, and needs a change request when the major number goes up.
- Spec: dio.json has the release in `version` and the update number and date in the new `update` field; before, `version` held the update number. The assistant tells the developer when the spec's version is not the project's. build_steps.py checks the version format; steps.md regenerated. llms.txt says where the version is and how to link to a fixed one.
- Prompt: project-instructions.md names the DIO version, so the prompt builder does too.
- Site: the version is next to the name on every page and on the home page, read from dio.json, with a link to the releases.
- README.md: the Version section and the file table.
- CI: a pull request to main fails when its version already has a tag.
- Standards and profiles: checked, no change needed.
- Tests: test_version_matches_newest_history_entry changed, because the version line now has the release number too. Added 3 spec tests and 1 prompt builder test. 114 Python tests and 10 prompt builder tests pass. The site was checked in headless Chromium at desktop and phone width.

## U-009 · 2026-12-22 · Commit #9

**Use cases:** DESIGN · **Also:** none · **Gate:** none (step 2 of the design approved on 2026-12-22; on develop for review before main)

**Why:** The developer asked for mind maps and flashcards, connected to everything else. This is step 2 of 4; website search and sketchnotes follow.

**Changed**
- Tools: dio_knowledge.py has the commands map (the project, one use case, or any item), cards (questions and answers taken from the documents, with CSV for apps such as Anki) and view (one offline page, .dio/knowledge.html, with search, mind map, flashcards and gaps). The page is built from the new tools/dio_view.html, loads nothing from the network and leaves out docs/security/ unless asked.
- Tools: a fact that wraps over several lines in a document is now read in full.
- Handbook: SDLC.md §18 has the three commands, and the rule that maps and cards only repeat approved facts and need no approval of their own.
- Spec: the knowledge method in dio.json; steps.md regenerated.
- Prompt: the "Project knowledge" section tells the assistant when to use map, cards and view, and never to write its own cards or maps.
- Site and README.md: the adoption steps name dio_view.html.
- Tests: the prompt builder test for the "Project knowledge" section and the adoption guide test, both from #8, changed because the section's heading grew and there is a third file to copy. Added 13 tests; 111 Python tests and 9 prompt builder tests pass. The page was checked in headless Chromium at desktop and phone width.

## U-008 · 2026-12-22 · Commit #8

**Use cases:** DESIGN · **Also:** none · **Gate:** none (design approved by Noaman Faisal Bin on 2026-12-22; on develop for review before main)

**Why:** The developer asked for everything in a project to be connected and searchable, and for this to be part of the process and the prompt. This is step 1 of 4 of the approved design; mind maps, flashcards, website search and sketchnotes follow.

**Changed**
- Tools: new tools/dio_knowledge.py builds a generated SQLite database, .dio/knowledge.db, from docs/ and the commit messages, and has the commands build, search, impact and gaps. Python standard library only; it uses dio_check.py to read commits and history.
- Handbook: new SDLC.md §18 (project knowledge). §4: gaps are listed before every gate. §13: gaps in the finish checks. §14: a change request's impact analysis starts from the impact list. §2, §12c and §17 match.
- Rule added: §12a, a test is named test_<Class>_<method>__<case> when two classes in the use case share the method name, because the method name alone does not say which one is tested.
- Spec: dio.json has the knowledge method, the gaps step before a gate and the test naming rule; steps.md regenerated by build_steps.py.
- Prompt: project-instructions.md has a "Project knowledge" section, so the prompt builder includes it in every prompt.
- Templates: pull request checklist, CI workflow (gaps as a warning), traceability.md.
- Profiles: what the tables hold for software, DevOps and data/ML.
- Site and README.md: the adoption steps name both tools. STANDARDS.md: 8.32 and PO.3 name the tool.
- CI: this repo's own documents must have no gaps.
- Tests: no existing test changed. Added 46 tests of the tool on a small fictional library project (tools/tests/sample), 2 spec tests and 1 prompt builder test. 98 Python tests and 9 prompt builder tests pass.

## U-007 · 2026-12-22 · Commit #7

**Use cases:** DESIGN · **Also:** none · **Gate:** none (on develop for review before main)

**Why:** The developer asked for a commit order: infrastructure commits first, then every commit names its use case and the methods it fills in or changes. The developer also agreed to four rules: infrastructure has a boundary and its own tag, one use case per commit, filling and changing are marked separately, and each commit records the tests that now pass.

**Changed**
- Handbook: SDLC.md §13 has the commit order (design, infrastructure, skeleton, failing tests, implementation, later changes) and the `Fills:`, `Changes:` and `Passes:` lines. §12a starts Phase 8 with infrastructure, tagged `[INFRA]`. §12b and §12c: a bundle is delivered one use case after another, one pull request each. §1, §2 and §4 (G5) match.
- Spec: dio.json P8, P9, G5 and the update method, with the commit order as data; steps.md regenerated by build_steps.py, which now renders and validates it.
- Checker: dio_check.py accepts `[INFRA]`, requires the three lines on commits that name a use case, allows several use cases only with a CR, BUG or INC ID or when no method is touched, and rejects commits without a use case once a method has been filled or changed.
- Templates: project-instructions.md (so the prompt builder too), pull request template, HISTORY.md.
- Profiles: what infrastructure commits and methods mean for software, DevOps and data/ML.
- Standards: STANDARDS.md 8.9 now names `[INFRA]` commits and G5. README.md matches.
- Tests: test_run__numbering_against_base changed, because its sample commit names a use case and now needs the three lines; the profile table test in prompt.test.mjs expects 10 rows instead of 8. Added 17 Python tests. 50 Python tests and 8 prompt builder tests pass.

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
