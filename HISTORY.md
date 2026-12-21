# Update history

This repo follows its own rules: every commit is `#<N> [IDs] summary` and adds one entry here, newest first.

## U-001 · 2026-12-21 · Commit #1

**Use cases:** DESIGN · **Also:** none · **Gate:** none

**Why:** Publish Developer is Owner as a standalone, project-agnostic SDLC that can be reused in any project, first defined for HearSeek 2.0.

**Changed**
- Docs: README.md, SDLC.md (principles, roles, 7 gates, 10 phases, update method, change request and bug methods, 15 security controls aligned with ISO 27001 Annex A and SOC 2, docs folder, traceability).
- Profiles: software, DevOps/infrastructure, data/ML.
- Templates: project instructions for AI assistants, the full docs/ folder, PR template, CI workflow with DIO and security checks.
- Tools: tools/dio_check.py checks commit message format, numbering against base, and HISTORY entries; 23 tests in tools/tests, all passing.
