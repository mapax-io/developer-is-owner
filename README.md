# Developer is Owner (DIO)

A design-first, test-first, fully traceable lifecycle for building things with an AI assistant, where **the developer owns every decision** and the AI drafts and implements only what the developer has approved.

DIO is project-agnostic. The same pipeline, numbering, history and change-control rules work for application development, DevOps and infrastructure, data and ML pipelines, or any project whose deliverables are versioned in a repository. What changes between project types is only *what* the design artifacts are; see [profiles/](profiles/).

## Why

- **Nothing is coded before it is designed and tested.** Requirements become stories, stories become use cases, use cases become diagrams, diagrams become an empty skeleton, the skeleton gets failing tests, and only then is anything implemented.
- **Everything traces both ways.** REQ → Q → US → UC → data → sequence step → method → test → commit → history entry.
- **Nothing changes silently.** Every change is one numbered commit plus one numbered history entry. Changes to approved work go through a change request.
- **Assurance, not "AI toy".** Controls drawn from ISO/IEC 27001:2022 Annex A and SOC 2, checked against OWASP ASVS and NIST SSDF, with an evidence pack per release.

## What is in this repo

| Path | What it is |
| --- | --- |
| [SDLC.md](SDLC.md) | The full lifecycle handbook: principles, roles, gates, phases, update method, change requests, bugs, release, security controls |
| [profiles/](profiles/) | How each phase maps to a project type: software, DevOps/infrastructure, data/ML |
| [templates/project-instructions.md](templates/project-instructions.md) | Paste-ready instructions for an AI assistant (Claude project instructions, `CLAUDE.md`, `AGENTS.md`, Cursor rules) |
| [templates/docs/](templates/docs/) | The `docs/` folder every DIO project starts with, each file pre-formatted |
| [templates/.github/](templates/.github/) | Pull request template and a CI workflow that enforces DIO rules and runs security scans |
| [tools/dio_check.py](tools/dio_check.py) | Checker for commit message format, commit numbering and `docs/HISTORY.md` entries |
| [HISTORY.md](HISTORY.md) | This repo's own update history, kept by DIO's rules |

## Adopt DIO in a project

1. Copy `templates/docs/` into the project as `docs/`.
2. Copy `templates/.github/` into the project's `.github/`, and `tools/dio_check.py` into `tools/`.
3. Open `templates/project-instructions.md`, pick the profile block for the project type, fill in the stack, and paste it into the assistant's instructions (or save it as `CLAUDE.md` at the repo root).
4. Make the first commit by the update method: `#1 [DESIGN] Adopt Developer is Owner`, with entry `U-001` in `docs/HISTORY.md` (replace `YYYY-MM-DD` with the date). Optionally install the checker as a commit-msg hook: `python tools/dio_check.py --message-file "$1"`.
5. Start Phase 1: requirements.

To check it was applied, ask the assistant in a new session to list the phases and gates before it does any work.

## Version

DIO itself is versioned by its own history. See [HISTORY.md](HISTORY.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
