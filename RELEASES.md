# Releases

Developer is Owner (DIO) has its own version, shown as `v1.0.0 · U-010 · 2026-12-22`: the release, then the newest update in it and that update's date. A version is released once `main` carries its git tag.

## When the number goes up

The question is always: what does this mean for a project that already follows DIO?

| Number | Goes up when | Examples |
| --- | --- | --- |
| Major, v**2**.0.0 | A project has to change its documents, its commits or the way it works to keep following DIO | A phase or gate added, removed or reordered; a new mandatory rule; an ID or commit format changed; the checker rejects what it accepted before; a tool command removed |
| Minor, v1.**1**.0 | Something is new, and a project can use it or leave it without changing anything it has done | A new tool command, optional template, profile or website feature; a rule relaxed |
| Patch, v1.0.**1** | The rules and features stay the same | Clearer wording, a typo, a bug fixed in the website or a tool |

- The biggest change in a release decides the number. The numbers to its right go back to 0.
- The first update after a release raises the version. Later updates raise it again only when they need a bigger step.
- Every merge to `main` is a release with a new version, because `main` is what projects and the website read.
- The developer decides the version and creates the tag. A released version is never changed or reused.

## Making a release

1. On `develop`, the version is the same in `spec/dio.json`, `SDLC.md`, `templates/project-instructions.md`, `templates/project-instructions-devops.md` and the top entry below. The tests check this.
2. The developer reviews and merges the pull request to `main`. CI rejects a version that already has a tag.
3. The developer tags `main`: `git fetch origin`, `git tag -a v1.0.0 origin/main -m "Developer is Owner v1.0.0"`, `git push origin v1.0.0`, with the new version in place of `v1.0.0`.

## v1.3.0 · 2026-12-26

**Updates:** U-015.

- DevOps projects draw their system: current system, cloud and network, platform, data and backups, failover and recovery, access and trust boundaries, monitoring and alerts, release pipeline, and module dependencies. The templates have a starter for each. A diagram a project does not need is marked so, with a reason.
- Every diagram's title says whether it shows today, a proposal or what is built.
- Sequence diagrams are now only for scenarios in which a wrong order causes harm. A module may come from a diagram, a decision, a measure or monitoring without a separate justification.
- `gaps` reports diagrams that are missing, still an example, or without a state.

A project that follows v1.2.0 can move to v1.3.0 without changing anything, and keeps the sequence diagrams it has. The new diagram gaps appear only in documents that have the new `Diagram:` headings. To adopt them in a DevOps project, copy those headings from the templates.

## v1.2.0 · 2026-12-25

**Updates:** U-013 to U-014.

- DevOps projects have ten steps of their own: discovery, requirements, scenarios, solution architecture, security, monitoring and reporting, detailed design, failing checks, implementation, and production.
- They also have their own prompt, their own page in the prompt builder, their own document templates and playbook, and checks in the project knowledge tool.
- A project with both software and infrastructure can use a combined prompt, with shared gates and numbering.
- A connector for Claude, at `https://dio.mapax.io/mcp`: Claude asks a few basic questions and builds the project's prompt. [CONNECTOR.md](CONNECTOR.md) says how to add it.
- The prompt can say what the project is for, who uses it and what it must do. The prompt builder has these fields too, all optional.
- The CI template no longer uses a hijacked version of the Trivy scanner. A project that copied the template should copy that step again, and replace its CI secrets if its CI ran on 19 or 20 March 2026.

A project that follows v1.1.0 can move to v1.2.0 without changing anything. A DevOps project that already follows the earlier phases can finish on them, or move to the new steps through a change request.

## v1.1.0 · 2026-12-22

The tag v1.1.0 was placed before U-011 and U-012 reached `main`, so it holds the same files as v1.0.0. Use v1.2.0 to get them.

**Updates:** U-011 to U-012.

- The website has an Explore page: search across all pages, a mind map, flashcards and a sketchnote of DIO itself.
- Projects can keep one-page sketchnotes of their use cases, approved by the developer and marked when they are out of date.

A project that follows v1.0.0 can move to v1.1.0 without changing anything.

## v1.0.0 · 2026-12-22

First numbered release. **Updates:** U-001 to U-010.

- The handbook: ten phases, seven gates approved by the developer, and the update, change request and bug methods.
- The standards map, and profiles for software, DevOps and data/ML projects.
- The machine-readable spec and step-by-step playbook for AI models.
- Templates, the commit and history checker, and the project knowledge tool with search, impact, gaps, mind map and flashcards.
- The website and prompt builder.
