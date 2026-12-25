# Developer is Owner (DIO)

A design-first, test-first, fully traceable lifecycle for building things with an AI assistant, where **the developer owns every decision** and the AI drafts and implements only what the developer has approved.

DIO is project-agnostic. The same pipeline, numbering, history and change-control rules work for application development, DevOps and infrastructure, data and ML pipelines, or any project whose deliverables are versioned in a repository. Software and data/ML projects share the same phases, and DevOps projects have ten steps of their own, from discovery to production; see [profiles/](profiles/).

## Why

- **Nothing is coded before it is designed and tested.** Requirements become stories, stories become use cases, use cases become diagrams, the infrastructure is set up, diagrams become an empty skeleton, the skeleton gets failing tests, and only then is anything implemented.
- **Everything traces both ways.** REQ → Q → US → UC → data → sequence step → method → test → commit → history entry.
- **Everything is connected and searchable.** One command finds any section or commit, lists what a change affects, or shows what is missing. Mind maps and flashcards come from the same documents, and one-page sketchnotes show a use case at a glance.
- **Nothing changes silently.** Every change is one numbered commit plus one numbered history entry, and after the skeleton every commit names its use case, the methods it fills in or changes, and the tests that now pass. Changes to approved work go through a change request.
- **Assurance, not "AI toy".** Controls drawn from ISO/IEC 27001:2022 Annex A and SOC 2, checked against OWASP ASVS and NIST SSDF, with an evidence pack per release.

## Website

The repo is also a static site: open `index.html` through any static host (it deploys to Vercel from `main` with no build step, see `vercel.json`). Only the connector needs Vercel, because it runs as a function. It has:

- **Handbook, profiles and templates**, rendered from the Markdown files in this repo, so the site never drifts from them.
- **Explore:** search across all pages, a mind map from phases to gates, documents and standards, flashcards, and a sketchnote of the pipeline ([sketchnotes/](sketchnotes/)). They come from `spec/knowledge.json`, which `tools/build_knowledge.py` generates.
- **Use with Claude:** how to add the DIO connector, so that Claude asks about your project and builds its prompt ([CONNECTOR.md](CONNECTOR.md)).
- **Prompt builder:** fill in your project and copy a ready prompt for your AI assistant. Software and data/ML projects have one page, built from `templates/project-instructions.md` and `profiles/README.md`. DevOps projects have their own page, which asks about platform, hosting, environments, security and reports, built from `templates/project-instructions-devops.md`. A third page combines the two for a project with both.

To preview locally: `python3 -m http.server` in the repo root, then open http://localhost:8000. To test the site and the connector: `npm ci`, then `npm test`.

## What is in this repo

| Path | What it is |
| --- | --- |
| [SDLC.md](SDLC.md) | The full lifecycle handbook: principles, roles, gates, phases, update method, change requests, bugs, release, security controls |
| [STANDARDS.md](STANDARDS.md) | What DIO takes from ISO 27001, SOC 2, OWASP (ASVS, Top 10, SAMM), NIST SSDF, SLSA, SBOM, ISO 42001 and DORA, mapped to gates and evidence |
| [spec/dio.json](spec/dio.json), [spec/steps.md](spec/steps.md), [llms.txt](llms.txt) | Machine-readable DIO for any AI model: every phase with inputs, steps, outputs, templates, exit criteria, gate and the standard controls that apply at that step. `steps.md` is generated from `dio.json` by `tools/build_steps.py` |
| [spec/devops.json](spec/devops.json), [spec/devops-steps.md](spec/devops-steps.md) | The same for DevOps projects; `devops.json` holds what is different and takes the rest from `dio.json` |
| [profiles/](profiles/) | How each phase maps to a project type: software, DevOps/infrastructure, data/ML |
| [templates/project-instructions.md](templates/project-instructions.md) | Paste-ready instructions for an AI assistant (Claude project instructions, `CLAUDE.md`, `AGENTS.md`, Cursor rules) |
| [templates/project-instructions-devops.md](templates/project-instructions-devops.md) | The same for DevOps projects; [project-instructions-combined.md](templates/project-instructions-combined.md) joins the two for a project with both |
| [templates/devops/docs/](templates/devops/docs/) | The documents a DevOps project copies over `docs/` |
| [templates/docs/](templates/docs/) | The `docs/` folder every DIO project starts with, each file pre-formatted |
| [templates/.github/](templates/.github/) | Pull request template and a CI workflow that enforces DIO rules and runs security scans |
| [tools/dio_check.py](tools/dio_check.py) | Checker for commit message format, commit order, use case, method and test lines, commit numbering and `docs/HISTORY.md` entries |
| [tools/dio_knowledge.py](tools/dio_knowledge.py) | Project knowledge: builds a generated SQLite database from a project's documents and commits, and answers `search`, `impact` (what a change affects) and `gaps` (what is missing); `map` and `cards` give a mind map and flashcards, `sketchnote` tracks whether one-page drawings are approved and up to date, and `view` puts all of it on one offline page, using [tools/dio_view.html](tools/dio_view.html) |
| [spec/knowledge.json](spec/knowledge.json) | The website's search text, mind map and flashcards, generated by `tools/build_knowledge.py` (run it after `tools/build_steps.py`) |
| [index.html](index.html), [assets/](assets/), [vercel.json](vercel.json) | The website and prompt builder; `assets/prompt.js` builds the prompt, `assets/vendor/` holds pinned copies of marked and DOMPurify |
| [CONNECTOR.md](CONNECTOR.md), [connector/](connector/), [api/mcp.mjs](api/mcp.mjs), [spec/questions.json](spec/questions.json) | The Claude connector, an MCP server at `https://dio.mapax.io/mcp`: how to use it, its code, and the questions it asks. It builds prompts with `assets/prompt.js`, like the website |
| [RELEASES.md](RELEASES.md) | DIO's own releases, and when its version number goes up |
| [HISTORY.md](HISTORY.md) | This repo's own update history, kept by DIO's rules |

## Adopt DIO in a project

1. Copy `templates/docs/` into the project as `docs/`. For a DevOps project, copy `templates/devops/docs/` over it and delete the files named in [profiles/devops.md](profiles/devops.md).
2. Copy `templates/.github/` into the project's `.github/`, and `tools/dio_check.py`, `tools/dio_knowledge.py` and `tools/dio_view.html` into `tools/`.
3. [Let Claude ask you the questions](CONNECTOR.md) and build your prompt, or do it by hand: open `templates/project-instructions.md`, or `templates/project-instructions-devops.md` for a DevOps project, fill it in (for a project with both, let the prompt builder combine them), and paste it into the assistant's instructions (or save it as `CLAUDE.md` at the repo root).
4. Make the first commit by the update method: `#1 [DESIGN] Adopt Developer is Owner`, with entry `U-001` in `docs/HISTORY.md` (replace `YYYY-MM-DD` with the date). Optionally install the checker as a commit-msg hook: `python tools/dio_check.py --message-file "$1"`.
5. Start Phase 1: requirements, or discovery for a DevOps project.

To check it was applied, ask the assistant in a new session to list the phases and gates before it does any work.

## Version

DIO has a release version, such as `v1.0.0`, and an update number, such as `U-010`. The release version tells you whether moving to a newer DIO affects your project; the update number points to the exact change in [HISTORY.md](HISTORY.md). The handbook, the spec, the website and every prompt show both.

[RELEASES.md](RELEASES.md) lists the releases and says when the major, minor and patch numbers go up. Each release is a git tag on `main`, so a project can stay on one version by linking to the tag instead of `main`.

## License

Apache License 2.0. See [LICENSE](LICENSE).
