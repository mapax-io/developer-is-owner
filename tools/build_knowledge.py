#!/usr/bin/env python3
"""Generate spec/knowledge.json: the website's search text, mind map, flashcards and sketchnotes for DIO itself.

    python tools/build_knowledge.py           # write spec/knowledge.json
    python tools/build_knowledge.py --check   # fail if it is out of date

The site has no build step, so the file is committed. Its map and cards repeat
spec/dio.json and spec/devops.json, and its search text repeats the Markdown pages. Never edit it by
hand, and run build_steps.py first, because the playbooks are searched too.
Projects that use DIO do not need this script; they use dio_knowledge.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import build_steps
import dio_knowledge as dk

slugify = dk.slugify
ROOT = Path(__file__).resolve().parent.parent
OUT = Path("spec/knowledge.json")
ROUTES = {
    "SDLC.md": "#/handbook",
    "STANDARDS.md": "#/standards",
    "CONNECTOR.md": "#/claude",
    "spec/steps.md": "#/steps",
    "spec/devops-steps.md": "#/steps/devops",
    "profiles/devops.md": "#/profiles/devops",
    "profiles/README.md": "#/profiles",
}


def route(path: str) -> str:
    return ROUTES.get(path, "#/doc/" + path)


def pages(root: Path) -> list[str]:
    folders = [p.relative_to(root).as_posix() for f in ("profiles", "templates") for p in sorted((root / f).rglob("*.md"))]
    return ["SDLC.md", "STANDARDS.md", "spec/steps.md", "spec/devops-steps.md", "CONNECTOR.md", "RELEASES.md", *folders]


def search_sections(root: Path) -> list[dict]:
    found = []
    for path in pages(root):
        anchor = ""
        for _line, heading, lines in dk.sections((root / path).read_text(encoding="utf-8")):
            title = heading.lstrip("#").strip()
            level = len(heading) - len(heading.lstrip("#"))
            if level in (2, 3):  # the site gives only these an anchor; deeper ones use the one above
                anchor = "::" + slugify(title)
            body = "\n".join(lines[1:] if heading else lines).strip()
            found.append({"heading": title or path, "level": level, "file": path, "href": route(path) + anchor, "body": body})
    return found


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {i}" for i in items)


def numbered(items: list[str]) -> str:
    return "\n".join(f"{n}. {i}" for n, i in enumerate(items, 1))


def phase_link(phase: dict, page: str = "#/steps") -> str:
    return page + "::" + slugify(f"{phase['id']} · {phase['name']}")


def leaf(label: str, href: str = "") -> dict:
    return {"label": label, "href": href} if href else {"label": label}


def phase_nodes(spec: dict, page: str = "#/steps") -> list[dict]:
    standards = {s["id"]: s["name"] for s in spec["standards"]}
    gates = {g["id"]: g for g in spec["gates"]}

    phases = []
    for p in spec["phases"]:
        parts = []
        if p["gate"]:
            parts.append({"label": f"Gate {p['gate']}", "href": "#/handbook::4-gates" if page == "#/steps" else phase_link(p, page), "children": [leaf(c) for c in gates[p["gate"]]["checks"]]})
        parts.append({"label": "Documents", "children": [leaf(o["file"], route(o["template"]) if (o.get("template") or "").endswith(".md") else "") for o in p["outputs"]]})
        parts.append({"label": "Standards", "children": [leaf(f"{standards[s['standard']]}: {s['control']}") for s in p["standards"]]})
        phases.append({"label": f"{p['id']} {p['name']}", "href": phase_link(p, page), "children": parts})
    return phases


def mind_map(spec: dict, devops: dict) -> dict:
    methods = [{"label": title, "href": "#/steps::" + slugify(heading), "children": [leaf(s) for s in spec["methods"][key]["steps"]]}
               for key, title, heading in METHODS]
    roles = [{"label": r["name"], "children": [leaf("Does: " + r["does"]), leaf("Never: " + r["never"])]} for r in spec["roles"]]
    return {"label": spec["name"], "children": [
        {"label": "Phases", "children": phase_nodes(spec)},
        {"label": "DevOps steps", "href": "#/profiles/devops", "children": phase_nodes(devops, DEVOPS_PAGE)},
        {"label": "Methods", "children": methods},
        {"label": "Roles", "href": "#/handbook::3-roles", "children": roles},
    ]}


DEVOPS_PAGE = "#/steps/devops"
METHODS = (
    ("update", "Update method", "Update method (every change)"),
    ("change_request", "Change request method", "Change request method"),
    ("bug", "Bug method", "Bug method"),
    ("knowledge", "Project knowledge", "Project knowledge (search, impact, gaps, mind map, flashcards, sketchnotes)"),
)


def flashcards(spec: dict, devops: dict) -> list[dict]:
    cards = []

    def card(deck: str, question: str, answer: str, href: str) -> None:
        id_ = hashlib.sha256(f"{question}\n{answer}".encode()).hexdigest()[:12]
        cards.append({"id": id_, "deck": deck, "question": question, "answer": answer, "href": href})

    def phase_cards(source: dict, start: str, decks: tuple[str, str], page: str, gate_link: str) -> None:
        phases = {p["id"]: p for p in source["phases"]}
        for p in source["phases"]:
            label = f"{p['id']} ({p['name']})"
            card(decks[0], f"{start}What is the goal of {label}?", p["goal"], phase_link(p, page))
            card(decks[0], f"{start}What must be true before {label} is finished?", bullets(p["exit_criteria"]), phase_link(p, page))
        for g in source["gates"]:
            p = phases[g["after"]]
            card(decks[1], f"{start}What does the developer check at {g['id']}, after {p['id']} ({p['name']})?", bullets(g["checks"]), gate_link or phase_link(p, page))

    phase_cards(spec, "", ("Phases", "Gates"), "#/steps", "#/handbook::4-gates")
    phase_cards(devops, "DevOps: ", ("DevOps", "DevOps"), DEVOPS_PAGE, "")
    for r in spec["roles"]:
        who = {"ai": "the AI assistant", "developer": "the developer", "stakeholder": "a stakeholder"}[r["id"]]
        card("Roles", f"What does {who} do?", r["does"], "#/handbook::3-roles")
        card("Roles", f"What may {who} never do?", r["never"], "#/handbook::3-roles")
    for i in spec["ids"]:
        name = i["artifact"][0].lower() + i["artifact"][1:]
        article = "an" if name[0] in "aeio" else "a"
        card("IDs", f"What does the ID of {article} {name} look like, and where does it live?", f"{i['format']}, in {i['file']}", "#/handbook::5-id-scheme")
    for key, title, heading in METHODS:
        card("Methods", f"When is this used: {title}?", spec["methods"][key]["when"], "#/steps::" + slugify(heading))
        card("Methods", f"What are the steps of this: {title}?", numbered(spec["methods"][key]["steps"]), "#/steps::" + slugify(heading))
    order = [f"{c['commits']}: {c['ids']}" for c in spec["methods"]["update"]["commit_order"]]
    card("Methods", "In what order do commits come?", numbered(order), "#/handbook::13-update-method")
    for s in spec["standards"]:
        used = [f"{p['id']} {p['name']}: {x['apply']}" for p in spec["phases"] for x in p["standards"] if x["standard"] == s["id"]]
        if used:
            card("Standards", f"Where does DIO apply {s['name']}?", bullets(used), "#/standards")
    return cards


def sketchnotes(root: Path) -> list[dict]:
    """Only drawings the developer approved and whose sources have not changed since."""
    found = []
    for path in sorted((root / "sketchnotes").glob("*.svg")):
        file = path.relative_to(root).as_posix()
        if dk.sketchnote_problem(root, file) is None:
            title, text, *_words = dk.drawing_text(path.read_text(encoding="utf-8")).splitlines()
            found.append({"file": file, "title": title, "text": text})
    return found


def collect(root: Path = ROOT) -> dict:
    spec, devops = build_steps.load("dio.json", root), build_steps.load("devops.json", root)
    return {"map": mind_map(spec, devops), "cards": flashcards(spec, devops), "sketchnotes": sketchnotes(root), "sections": search_sections(root)}


def render(data: dict) -> str:
    """One card and one section per line, so a change shows as a small diff."""
    def lines(items: list[dict]) -> str:
        return ",\n".join(json.dumps(i, ensure_ascii=False) for i in items)

    tree = json.dumps(data["map"], ensure_ascii=False, indent=1)
    return f'{{"generated": "by tools/build_knowledge.py; do not edit",\n"map": {tree},\n"cards": [\n{lines(data["cards"])}\n],\n"sketchnotes": [\n{lines(data["sketchnotes"])}\n],\n"sections": [\n{lines(data["sections"])}\n]}}\n'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if spec/knowledge.json is out of date")
    args = parser.parse_args(argv)
    text = render(collect())
    out = ROOT / OUT
    if args.check:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            print(f"{OUT} is out of date. Run: python tools/build_knowledge.py")
            return 1
        print(f"{OUT} up to date")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
