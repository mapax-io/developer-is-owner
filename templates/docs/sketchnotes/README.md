# Sketchnotes

A sketchnote is a one-page drawing of one use case, for people who would rather look than read. It is optional, drawn by the AI when the developer asks, and approved by the developer. It is never evidence: the approved documents are.

## Drawing one

1. Copy `UC-000-template.svg` to `UC-<id>.svg` and draw in it. Keep `<title>` (what it shows) and `<desc>` (the same in a sentence or two, for people who cannot see it).
2. Draw only what the documents say: who wants something, the main steps, what can go wrong, what is stored. Leave out what is not written down, or raise a query.
3. Keep it to one page and few words. Keep words as `<text>`, so they can be searched. No scripts and nothing loaded from elsewhere.
4. Record what it was drawn from: `python tools/dio_knowledge.py sketchnote docs/sketchnotes/UC-<id>.svg --from docs/use-cases.md#UC-<id> docs/sequence/UC-<id>.md`
5. Show it to the developer. Only after they approve it in writing: `python tools/dio_knowledge.py sketchnote docs/sketchnotes/UC-<id>.svg --approved-by <developer>`

`python tools/dio_knowledge.py sketchnote` lists every sketchnote and its state. One that waits for approval, was changed after it, or whose source changed is a gap until it is redrawn or checked, recorded again and approved.
