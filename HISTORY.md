# Update history

This repo follows its own rules: every commit is `#<N> [IDs] summary` and adds one entry here, newest first.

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
