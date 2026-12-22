# Developer is Owner (DIO)

A design-first, test-first, fully traceable lifecycle for building things with an AI assistant, where **the developer owns every decision** and the AI drafts and implements only what the developer has approved.

DIO is project-agnostic. The same pipeline, numbering, history and change-control rules work for application development, DevOps and infrastructure, data and ML pipelines, or any project whose deliverables are versioned in a repository. What changes between project types is only *what* the design artifacts are; see [profiles/](profiles/).

## Why

- **Nothing is coded before it is designed and tested.** Requirements become stories, stories become use cases, use cases become diagrams, the infrastructure is set up, diagrams become an empty skeleton, the skeleton gets failing tests, and only then is anything implemented.
- **Everything traces both ways.** REQ → Q → US → UC → data → sequence step → method → test → commit → history entry.
- **Everything is connected and searchable.** One command finds any section or commit, lists what a change affects, or shows what is missing. Mind maps and flashcards come from the same documents.
- **Nothing changes silently.** Every change is one numbered commit plus one numbered history entry, and after the skeleton every commit names its use case, the methods it fills in or changes, and the tests that now pass. Changes to approved work go through a change request.
- **Assurance, not "AI toy".** Controls drawn from ISO/IEC 27001:2022 Annex A and SOC 2, checked against OWASP ASVS and NIST SSDF, with an evidence pack per release.

## Website

The repo is also a static site: open `index.html` through any static host (it deploys to Vercel from `main` with no build step, see `vercel.json`). It has:

- **Handbook, profiles and templates**, rendered from the Markdown files in this repo, so the site never drifts from them.
- **Prompt builder:** enter a project name, project type, stack and rules, and copy a ready prompt for your AI assistant, built from `templates/project-instructions.md` and `profiles/README.md`.

To preview locally: `python3 -m http.server` in the repo root, then open http://localhost:8000.

## What is in this repo

| Path | What it is |
| --- | --- |
| [SDLC.md](SDLC.md) | The full lifecycle handbook: principles, roles, gates, phases, update method, change requests, bugs, release, security controls |
| [STANDARDS.md](STANDARDS.md) | What DIO takes from ISO 27001, SOC 2, OWASP (ASVS, Top 10, SAMM), NIST SSDF, SLSA, SBOM, ISO 42001 and DORA, mapped to gates and evidence |
| [spec/dio.json](spec/dio.json), [spec/steps.md](spec/steps.md), [llms.txt](llms.txt) | Machine-readable DIO for any AI model: every phase with inputs, steps, outputs, templates, exit criteria, gate and the standard controls that apply at that step. `steps.md` is generated from `dio.json` by `tools/build_steps.py` |
| [profiles/](profiles/) | How each phase maps to a project type: software, DevOps/infrastructure, data/ML |
| [templates/project-instructions.md](templates/project-instructions.md) | Paste-ready instructions for an AI assistant (Claude project instructions, `CLAUDE.md`, `AGENTS.md`, Cursor rules) |
| [templates/docs/](templates/docs/) | The `docs/` folder every DIO project starts with, each file pre-formatted |
| [templates/.github/](templates/.github/) | Pull request template and a CI workflow that enforces DIO rules and runs security scans |
| [tools/dio_check.py](tools/dio_check.py) | Checker for commit message format, commit order, use case, method and test lines, commit numbering and `docs/HISTORY.md` entries |
| [tools/dio_knowledge.py](tools/dio_knowledge.py) | Project knowledge: builds a generated SQLite database from a project's documents and commits, and answers `search`, `impact` (what a change affects) and `gaps` (what is missing); `map` and `cards` give a mind map and flashcards, and `view` puts all of it on one offline page, using [tools/dio_view.html](tools/dio_view.html) |
| [index.html](index.html), [assets/](assets/), [vercel.json](vercel.json) | The website and prompt builder; `assets/prompt.js` builds the prompt, `assets/vendor/` holds pinned copies of marked and DOMPurify |
| [RELEASES.md](RELEASES.md) | DIO's own releases, and when its version number goes up |
| [HISTORY.md](HISTORY.md) | This repo's own update history, kept by DIO's rules |

## Adopt DIO in a project

1. Copy `templates/docs/` into the project as `docs/`.
2. Copy `templates/.github/` into the project's `.github/`, and `tools/dio_check.py`, `tools/dio_knowledge.py` and `tools/dio_view.html` into `tools/`.
3. Open `templates/project-instructions.md`, pick the profile block for the project type, fill in the stack, and paste it into the assistant's instructions (or save it as `CLAUDE.md` at the repo root).
4. Make the first commit by the update method: `#1 [DESIGN] Adopt Developer is Owner`, with entry `U-001` in `docs/HISTORY.md` (replace `YYYY-MM-DD` with the date). Optionally install the checker as a commit-msg hook: `python tools/dio_check.py --message-file "$1"`.
5. Start Phase 1: requirements.

To check it was applied, ask the assistant in a new session to list the phases and gates before it does any work.

## Version

DIO has a release version, such as `v1.0.0`, and an update number, such as `U-010`. The release version tells you whether moving to a newer DIO affects your project; the update number points to the exact change in [HISTORY.md](HISTORY.md). The handbook, the spec, the website and every prompt show both.

[RELEASES.md](RELEASES.md) lists the releases and says when the major, minor and patch numbers go up. Each release is a git tag on `main`, so a project can stay on one version by linking to the tag instead of `main`.

## License

Apache License 2.0. See [LICENSE](LICENSE).
