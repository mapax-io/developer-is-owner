# Update history

This repo follows its own rules: every commit is `#<N> [IDs] summary` and adds one entry here, newest first.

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
