#!/usr/bin/env python3
"""Developer is Owner (DIO) project knowledge: search, impact, gaps, mind map, flashcards and sketchnotes.

Reads the approved Markdown documents and the commit messages, and builds one
SQLite file, ``.dio/knowledge.db``, holding every item, the links between items
and a full-text index. The file is generated on every run and ignored by git:
the documents stay the source of truth, and deleting it loses nothing.

Usage:
    python tools/dio_knowledge.py build                 # build the database only
    python tools/dio_knowledge.py search restore backup # find sections and commits
    python tools/dio_knowledge.py impact UC-004         # what a change to this item affects
    python tools/dio_knowledge.py gaps                  # what is missing; --strict fails if anything is
    python tools/dio_knowledge.py map UC-004            # mind map of one item, or of the project without one
    python tools/dio_knowledge.py cards --csv           # flashcards, for apps such as Anki
    python tools/dio_knowledge.py sketchnote            # state of every sketchnote in docs/sketchnotes/
    python tools/dio_knowledge.py sketchnote FILE --from docs/use-cases.md#UC-004 docs/sequence/UC-004.md
    python tools/dio_knowledge.py sketchnote FILE --approved-by NAME   # only after the developer approved it
    python tools/dio_knowledge.py view                  # all of it as one offline page, .dio/knowledge.html

An item is an ID (REQ-001, UC-004, #27), a class, a method (ISearchService.search),
an entity or a test. In a DevOps project, which has docs/module-design.md, a module
counts as a class and an operation or resource (network.subnet) as a method. Items are read only from docs/ (and a root HISTORY.md or
BUGS.md); every other Markdown file git knows is searchable. Needs dio_check.py
and, for view, dio_view.html beside it, and nothing outside Python's standard library.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import html
import json
import re
import sqlite3
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import dio_check as dc

ID = r"(?:REQ|US|UC|Q|ADR|CR|BUG|INC)-\d{3,}"
ID_RE = re.compile(rf"\b{ID}\b")
ID_HEADING_RE = re.compile(rf"^#{{1,6}} ({ID})\b[: ]*(.*)$")
HEADING_RE = re.compile(r"^#{1,6} +(.*)$")
FIELD_RE = re.compile(r"^(?:- )?\*\*(.+?):?\*\*:?\s*(.*)$")
PARTICIPANT_RE = re.compile(r"^\s*(?:create )?(participant|actor) (\S+)(?: as (.+?))?\s*$")
MESSAGE_RE = re.compile(r"^\s*(\w+)\s*(--?>>?|--?x|--?\))\s*[+-]?(\w+)\s*:\s*(.+?)\s*$")
FLOW_RE = re.compile(r"^- ([AE]\d+)\b\s*(?:\([^)]*\))?\s*:\s*(.+)$")
NUMBERED_RE = re.compile(r"^\d+\. ")
TEST_RE = re.compile(r"^test_(.+?)__")

# The system diagrams of a DevOps project, under '## Diagram: <name>' in these documents
DIAGRAMS = {
    "docs/discovery.md": ["Current system"],
    "docs/architecture.md": ["Cloud and network", "Platform", "Data and backups", "Failover and recovery"],
    "docs/security/measures.md": ["Access and trust boundaries"],
    "docs/monitoring.md": ["Monitoring and alerts"],
    "docs/module-design.md": ["Module dependencies", "Release pipeline"],
}
DIAGRAM_TITLE_RE = re.compile(r"^\s*title:\s*(.+?)\s*$|^!\[(.*?)\]\(")
DIAGRAM_STATE_RE = re.compile(r"\((?:today|proposed|built), [^)]*\d[^)]*\)")
# Where a DevOps module may come from without the developer having to justify it
MODULE_SOURCE_RE = re.compile(r"\b(?:UC|ADR)-\d{3,}|\b(?:diagram|measure|monitoring|alert)", re.IGNORECASE)

KINDS = {"REQ": "requirement", "US": "story", "UC": "use case", "Q": "query", "ADR": "decision", "CR": "change request", "BUG": "bug", "INC": "incident"}
KIND_ORDER = ("requirement", "story", "use case", "decision", "sketchnote", "entity", "class", "method", "test", "change request", "bug", "incident", "commit")
CLASS_LINKS = ("uses", "depends on", "realizes", "creates", "inherits")

SCHEMA = """
CREATE TABLE item (id TEXT PRIMARY KEY, kind TEXT, title TEXT, file TEXT, line INTEGER);
CREATE TABLE link (src TEXT, rel TEXT, dst TEXT, file TEXT, line INTEGER, UNIQUE (src, rel, dst));
CREATE INDEX link_dst ON link (dst, rel);
CREATE TABLE card (id TEXT PRIMARY KEY, deck TEXT, question TEXT, answer TEXT, item TEXT, file TEXT, line INTEGER);
CREATE TABLE about (name TEXT PRIMARY KEY, value TEXT);
CREATE TABLE problem (message TEXT, file TEXT, line INTEGER);
CREATE VIRTUAL TABLE section USING fts5 (heading, body, file UNINDEXED, line UNINDEXED, tokenize = 'porter unicode61');
"""


class KnowledgeError(Exception):
    """A request the tool cannot answer."""


@dataclass(frozen=True)
class Hit:
    file: str
    line: int
    heading: str
    snippet: str


@dataclass(frozen=True)
class Row:
    line: int
    cells: dict[str, str]


@dataclass(frozen=True)
class Card:
    id: str
    deck: str
    question: str
    answer: str
    item: str
    where: str


# --- reading Markdown --------------------------------------------------------


def split_cells(line: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", line.strip().removeprefix("|").removesuffix("|"))
    return [c.strip().replace("\\|", "|") for c in cells]


def names(cell: str) -> list[str]:
    """Split a comma-separated cell, ignoring commas inside brackets, and drop any parameters."""
    parts = re.split(r",(?![^(\[]*[)\]])", cell)
    return [p.split("(")[0].strip().strip("`") for p in parts if p.strip().strip("`-")]


def first_name(cell: str) -> str:
    return next(iter(names(cell)), "")


def named(id_: str, title: str) -> str:
    return f"{id_} ({title})" if title else id_


def is_placeholder(text: str) -> bool:
    return not text.strip() or text.strip().startswith("<")


def sections(text: str) -> list[tuple[int, str, list[str]]]:
    """Return (line, heading line, lines) for each section; '#' inside code fences is not a heading."""
    found: list[tuple[int, str, list[str]]] = [(1, "", [])]
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and HEADING_RE.match(line):
            found.append((number, line, []))
        found[-1][2].append(line)
    return [s for s in found if any(line.strip() for line in s[2])]


def logical_lines(lines: list[str], start: int) -> list[tuple[int, str]]:
    """Join a wrapped line to the one it continues, so a fact is never cut off half way."""
    joined: list[tuple[int, str]] = []
    fenced = open_line = False
    for number, line in enumerate(lines, start):
        text = line.strip()
        if text.startswith("```"):
            fenced = not fenced
        starts_new = fenced or not text or re.match(r"[-*+|#>`]|\d+\. ", text)
        if starts_new or not open_line:
            joined.append((number, text))
        else:
            joined[-1] = (joined[-1][0], f"{joined[-1][1]} {text}")
        open_line = bool(text) and not fenced and text[0] not in "|#`"
    return joined


def slugify(text: str) -> str:
    """A heading's anchor on the DIO website, the same as slugify() in assets/prompt.js."""
    return re.sub(r"\s+", "-", re.sub(r"[^A-Za-z0-9_\s-]", "", text.lower()).strip())


# --- sketchnotes -------------------------------------------------------------

SKETCH_RE = re.compile(r"(?:docs/)?sketchnotes/(?!UC-000)[^/]+\.svg")
RECORD_RE = re.compile(r"\n?<metadata id=\"dio\">(.*?)</metadata>", re.S)


def fingerprint(text: str) -> str:
    return hashlib.sha256(" ".join(text.split()).encode()).hexdigest()[:16]


def source_text(repo: Path, source: str) -> str | None:
    """Text of a file, or of the section 'file#UC-004' or 'file#heading-anchor'; None when it does not exist."""
    file, _, anchor = source.partition("#")
    if not (repo / file).is_file():
        return None
    text = (repo / file).read_text(encoding="utf-8", errors="replace")
    if not anchor:
        return text
    for _line, heading, lines in sections(text):
        match = ID_HEADING_RE.match(heading)
        if (match and match[1] == anchor) or (heading and slugify(heading.lstrip("#")) == anchor):
            return "\n".join(lines)
    return None


def read_record(svg: str) -> tuple[list[tuple[str, str]], str]:
    """Return ([(source, fingerprint)], approval) from the drawing's <metadata id="dio">."""
    match = RECORD_RE.search(svg)
    lines = html.unescape(match[1]).splitlines() if match else []
    pairs = [line.strip().partition(": ") for line in lines]
    sources = [tuple(value.rsplit(" ", 1)) for key, _, value in pairs if key == "source" and " " in value]
    return sources, next((value for key, _, value in pairs if key == "approved"), "")


def write_record(path: Path, sources: list[tuple[str, str]], approval: str) -> None:
    svg = RECORD_RE.sub("", path.read_text(encoding="utf-8"))
    lines = [f"source: {source} {mark}" for source, mark in sources] + [f"approved: {approval}"]
    record = '\n<metadata id="dio">\n' + html.escape("\n".join(lines), quote=False) + "\n</metadata>"
    path.write_text(re.sub(r"<svg\b[^>]*>", lambda m: m[0] + record, svg, count=1), encoding="utf-8")


def drawing_text(svg: str) -> str:
    """The words in a drawing. Raises KnowledgeError when it is broken or could run or load something."""
    if "<!DOCTYPE" in svg or "<!ENTITY" in svg:
        raise KnowledgeError("cannot be used: it has a DOCTYPE")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as exc:
        raise KnowledgeError(f"cannot be used: it is not valid SVG ({exc})") from exc
    words = []
    for element in root.iter():
        tag = str(element.tag).rpartition("}")[2]
        if tag in ("script", "foreignObject"):
            raise KnowledgeError(f"cannot be used: it contains <{tag}>")
        for name, value in element.attrib.items():
            name = name.rpartition("}")[2].lower()
            if name.startswith("on") or (name == "href" and not value.startswith(("#", "data:image/"))):
                raise KnowledgeError(f"cannot be used: it runs or loads something ({name})")
        if tag in ("title", "desc", "text", "tspan"):
            words.extend(part.strip() for part in (element.text, element.tail if tag == "tspan" else "") if part and part.strip())
    return "\n".join(words)


def sketchnote_problem(repo: Path, file: str) -> str | None:
    """Why this sketchnote does not count yet, or None when it is approved and up to date."""
    svg = (repo / file).read_text(encoding="utf-8", errors="replace")
    try:
        drawing_text(svg)
    except KnowledgeError as exc:
        return str(exc)
    sources, approval = read_record(svg)
    if not sources:
        return "does not say what it was drawn from"
    for source, mark in sources:
        text = source_text(repo, source)
        if text is None:
            return f"is out of date: {source} no longer exists"
        if fingerprint(text) != mark:
            return f"is out of date: {source} has changed"
    if not approval or approval == "no":
        return "is waiting for the developer's approval"
    if approval.rpartition(" ")[2] != fingerprint(RECORD_RE.sub("", svg)):
        return "was changed after it was approved"
    return None


def record_sources(repo: Path, file: str, sources: list[str]) -> None:
    marks = []
    for source in sources:
        text = source_text(repo, source)
        if text is None:
            raise KnowledgeError(f"no such source: {source}")
        marks.append((source, fingerprint(text)))
    write_record(repo / file, marks, "no")


def record_approval(repo: Path, file: str, name: str) -> None:
    problem = sketchnote_problem(repo, file)
    if problem and "waiting" not in problem and "after it was approved" not in problem:
        raise KnowledgeError(f"{file} {problem}")
    svg = (repo / file).read_text(encoding="utf-8")
    mark = fingerprint(RECORD_RE.sub("", svg))
    write_record(repo / file, read_record(svg)[0], f"{date.today()} by {' '.join(name.split())}, drawing {mark}")


class Builder:
    def __init__(self, repo: Path, db: sqlite3.Connection):
        self.repo = repo
        self.db = db
        self.file = ""

    def item(self, id_: str, kind: str, title: str, line: int) -> None:
        old = self.db.execute("SELECT file, line FROM item WHERE id = ?", (id_,)).fetchone()
        if old:
            self.problem(f"{id_} is already defined at {old[0]}:{old[1]}", line)
            return
        self.db.execute("INSERT INTO item VALUES (?, ?, ?, ?, ?)", (id_, kind, title, self.file, line))

    def link(self, src: str, rel: str, dst: str, line: int) -> None:
        self.db.execute("INSERT OR IGNORE INTO link VALUES (?, ?, ?, ?, ?)", (src, rel, dst, self.file, line))

    def problem(self, message: str, line: int) -> None:
        self.db.execute("INSERT INTO problem VALUES (?, ?, ?)", (message, self.file, line))

    def card(self, deck: str, item: str, question: str, answer: str, line: int) -> None:
        """A flashcard repeats one fact; its ID changes with the fact, so a changed fact is asked again."""
        answer = answer.strip()
        if is_placeholder(answer) or answer in ("...", "-") or answer.lower() == "none":
            return
        id_ = hashlib.sha256(f"{question}\n{answer}".encode()).hexdigest()[:12]
        self.db.execute("INSERT OR IGNORE INTO card VALUES (?, ?, ?, ?, ?, ?, ?)", (id_, deck, question, answer, item, self.file, line))

    def rows(self, text: str, first_column: str) -> list[Row]:
        """Rows of every table whose first header cell is first_column; a row with the wrong width is a problem."""
        found, header, fenced = [], None, False
        for number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            if fenced or not line.lstrip().startswith("|"):
                header = None
                continue
            cells = split_cells(line)
            if header is None:
                header = cells
            elif header[0] != first_column or all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            elif len(cells) != len(header):
                self.problem(f"row has {len(cells)} cells, its table has {len(header)}", number)
            else:
                found.append(Row(number, dict(zip(header, cells))))
        return found

    # --- one reader per document ---

    def requirements(self, text: str) -> None:
        for row in self.rows(text, "ID"):
            id_, statement = row.cells["ID"], row.cells.get("Statement", "")
            if statement.endswith("The system shall ...") or not statement:
                continue  # unedited template row
            if not re.fullmatch(r"REQ-\d{3,}", id_):
                self.problem(f"{id_!r} is not a requirement ID such as REQ-001", row.line)
                continue
            self.item(id_, "requirement", row.cells.get("Title", ""), row.line)
            if row.cells.get("Status") == "Retired" or row.cells.get("Priority", "").startswith("Won"):
                self.link(id_, "is", "not planned", row.line)
                continue
            label = named(id_, row.cells.get("Title", ""))
            self.card("requirement", id_, f"What must be true for {label}?", statement, row.line)
            self.card("requirement", id_, f"How do we know that {label} is met?", row.cells.get("Acceptance criterion", ""), row.line)

    def id_sections(self, text: str) -> None:
        """Stories, use cases or scenarios, decisions, queries, change requests, bugs and incidents: one '## ID: title' section each."""
        fields = {"Covers": "covers", "Answers": "answers", "About": "is about", "Impact": "affects", "Use case": "is about", "Follow-up": "led to"}
        for start, heading, lines in sections(text):
            match = ID_HEADING_RE.match(heading)
            if not match or match[2].startswith("<") or any("YYYY-MM-DD" in line for line in lines):
                continue  # not an ID, or an unedited template section
            id_ = match[1]
            self.item(id_, KINDS[id_.split("-")[0]], match[2].strip(), start)
            readable = logical_lines(lines, start)
            self.section_cards(id_, match[2].strip(), readable)
            if id_.startswith("ADR-") and is_placeholder(next((m[2] for _, line in readable if (m := FIELD_RE.match(line)) and m[1] == "Chosen by"), "")):
                self.problem(f"{id_} has not been chosen by the developer", start)
            for number, line in readable:
                field = FIELD_RE.match(line)
                if not field:
                    continue
                if field[1] in fields:
                    for target in ID_RE.findall(field[2]):
                        self.link(id_, fields[field[1]], target, number)
                elif field[1] == "Strict order" and self.file == "docs/scenarios.md" and field[2].lower().startswith("yes"):
                    self.link(id_, "needs", "a sequence diagram", number)
                elif field[1] == "Data touched":
                    for entity in names(field[2]):
                        if not is_placeholder(entity):
                            self.link(id_, "touches", entity, number)

    def section_cards(self, id_: str, title: str, lines: list[tuple[int, str]]) -> None:
        label, kind = named(id_, title), KINDS[id_.split("-")[0]]
        values = {m[1]: (m[2], number) for number, line in lines if (m := FIELD_RE.match(line))}
        if kind == "query" and "Question" in values and "Answer" in values:
            self.card(kind, id_, f"{id_}: {values['Question'][0]}", *values["Answer"])
        elif kind == "decision" and "Chosen" in values and not is_placeholder(values.get("Chosen by", ("",))[0]):
            self.card(kind, id_, f"What was chosen in {label}?", *values["Chosen"])
            if "Reason" in values:
                self.card(kind, id_, f"Why was this chosen in {label}: {values['Chosen'][0]}?", *values["Reason"])
        elif kind == "bug" and "Cause" in values:
            self.card(kind, id_, f"What caused {label}?", *values["Cause"])
        elif kind == "incident" and "Root cause" in values:
            self.card(kind, id_, f"What caused {label}?", *values["Root cause"])
        elif kind == "use case":
            steps, in_main = [], False
            for number, line in lines:
                if field := FIELD_RE.match(line):
                    in_main = field[1] == "Main flow"
                elif in_main and NUMBERED_RE.match(line) and not line.endswith(". ..."):
                    steps.append((line, number))
                elif flow := FLOW_RE.match(line):
                    when, arrow, response = re.sub("→", "->", flow[2]).partition("->")
                    if arrow and not is_placeholder(when):
                        self.card(kind, id_, f"{label}: what happens in {flow[1]}, {when.strip()}?", response, number)
                    elif not arrow and flow[1].startswith("A"):
                        self.card(kind, id_, f"{label}: what happens in alternate flow {flow[1]}?", flow[2], number)
            if steps:
                self.card(kind, id_, f"What are the steps of {label}?", "\n".join(line for line, _ in steps), steps[0][1])

    def data_design(self, text: str) -> None:
        in_specs = False
        for start, heading, lines in sections(text):
            if heading.startswith("## "):
                in_specs = heading == "## Entity specs"
            elif in_specs and heading.startswith("### ") and heading != "### entity_a":
                entity = heading[4:].strip(" `")
                self.item(entity, "entity", "", start)
                for number, line in logical_lines(lines, start):
                    if line.startswith("Classification:"):
                        self.card("entity", entity, f"Who may see {entity}, and how is it classified?", line, number)
        for row in self.rows(text, "Use case"):
            use_case = row.cells["Use case"]
            for entity, access in list(row.cells.items())[1:]:
                if access and entity not in ("entity_a", "entity_b"):
                    self.link(use_case, "touches", entity.strip("`"), row.line)

    def sequence(self, text: str, use_case: str) -> None:
        participants: dict[str, tuple[str, str]] = {}
        step = 0
        for number, line in enumerate(text.splitlines(), 1):
            if match := PARTICIPANT_RE.match(line):
                participants[match[2]] = (match[1], (match[3] or match[2]).strip('"'))
            elif match := MESSAGE_RE.match(line):
                step += 1
                id_ = f"{use_case} step {step}"
                self.item(id_, "step", match[4], number)
                self.link(use_case, "has step", id_, number)
                kind, receiver = participants.get(match[3], ("participant", match[3]))
                if kind == "participant" and not match[2].startswith("--"):
                    self.link(id_, "calls", f"{receiver}.{first_name(match[4])}", number)

    def design_table(self, text: str, first_column: str, wanted: dict[str, str]) -> None:
        """A DevOps table whose rows answer requirements; wanted is {column that may not be empty: what is missing}."""
        for row in self.rows(text, first_column):
            name = row.cells[first_column]
            for column, message in wanted.items():
                if is_placeholder(row.cells.get(column, "")) or row.cells[column] == "-":
                    self.problem(f"{first_column.lower()} {name!r} {message}", row.line)
            for requirement in ID_RE.findall(row.cells.get("REQ", "")):
                self.link(f"{first_column.lower()} {name}", "answers", requirement, row.line)

    def monitoring(self, text: str) -> None:
        self.design_table(text, "Target", {"Goal and period": "has no goal"})
        self.design_table(text, "Alert", {"Owner": "has no owner", "Runbook": "has no runbook"})
        for row in self.rows(text, "Alert"):
            runbook = row.cells.get("Runbook", "").strip("`")
            if not is_placeholder(runbook) and runbook != "-":
                self.link(f"alert {row.cells['Alert']}", "has runbook", runbook, row.line)

    def diagrams(self, text: str) -> None:
        """System diagrams of a document that has been started: a table row or a diagram that is no longer the template's."""
        drawn = {h[len("## Diagram:"):].strip(): (line, lines) for line, h, lines in sections(text) if h.startswith("## Diagram:")}
        if not drawn or "UC-000" in text:
            return  # a document without these headings, or an unedited template
        problems, started = [], bool(re.search(r"^\|(?: *:?-+:? *\|)+ *\n\|", text, re.MULTILINE))
        for name, (line, lines) in drawn.items():
            fields = [m for text_ in lines if (m := FIELD_RE.match(text_))]
            if any(m[1] == "Not needed" and not is_placeholder(m[2]) for m in fields):
                started = True
                continue
            titles = [(m[1] or m[2]).strip("\"'") for text_ in lines if (m := DIAGRAM_TITLE_RE.match(text_))]
            if any(title.startswith("Example") for title in titles):
                problems.append((f"diagram {name!r} is still the template's example; draw it or mark it not needed", line))
                continue
            started = True
            if not titles and not any(text_.lstrip().startswith("```") for text_ in lines):
                problems.append((f"diagram {name!r} is neither drawn nor marked not needed", line))
            elif not titles or not all(DIAGRAM_STATE_RE.search(title) for title in titles):
                problems.append((f"diagram {name!r} does not say in its title whether it shows today, proposed or built, with a date or version", line))
        problems += [(f"diagram {name!r} is missing; draw it or mark it not needed", 1) for name in DIAGRAMS[self.file] if name not in drawn]
        if started:
            for message, line in problems:
                self.problem(message, line)

    def runbooks(self, text: str) -> None:
        for line, heading, _lines in sections(text):
            if heading.startswith("### ") and not is_placeholder(heading[4:]):
                self.link(heading[4:].strip(), "is", "a runbook", line)

    def class_diagram(self, text: str) -> None:
        if "UC-000" in text:
            return  # unedited template
        # docs/module-design.md of a DevOps project has the same tables under its own column names
        devops = self.file == "docs/module-design.md"
        class_, from_, to, method_ = ("Module", "From module", "To module", "Resource") if devops else ("Class", "From class", "To class", "Method")
        for row in self.rows(text, class_):
            source, why = row.cells.get("Source", ""), row.cells.get("Justification (developer)", "")
            for name in names(row.cells[class_]):
                self.item(name, "class", row.cells.get("Kind", ""), row.line)
                if MODULE_SOURCE_RE.search(source) if devops else source.startswith("UC-"):
                    continue
                if is_placeholder(why) or why.lower() in ("not needed", "-", "none"):
                    self.problem(f"{name} has no justification from the developer", row.line)
                else:
                    self.card("class", name, f"Why does {name} exist?", why, row.line)
        for row in self.rows(text, from_):
            for src in names(row.cells[from_]):
                for dst in names(row.cells.get(to, "")):
                    self.link(src, row.cells.get("Relation", ""), dst, row.line)
        for row in self.rows(text, method_):
            method = first_name(row.cells[method_])
            if "." not in method:
                example = "resource such as network.subnet" if devops else "method such as ISearchService.search(query: str)"
                self.problem(f"{row.cells[method_]!r} is not a {example}", row.line)
                continue
            self.item(method, "method", row.cells[method_], row.line)
            self.link(method.rpartition(".")[0], "has method", method, row.line)
            self.card("method", method, f"What can {method} raise?", row.cells.get("Raises", ""), row.line)
            from_step = row.cells.get("From", "")
            if from_step.startswith("UC-"):
                self.link(method, "comes from", "a sequence step", row.line)
                if devops:  # a scenario may have no sequence diagram, so the table itself connects the two
                    for use_case in ID_RE.findall(from_step):
                        self.link(use_case, "delivers", method, row.line)

    def traceability(self, text: str) -> None:
        for row in self.rows(text, "REQ"):
            for use_case in ID_RE.findall(row.cells.get("UC", "")):
                for method in names(row.cells.get("Methods", row.cells.get("Resources", ""))):
                    self.link(use_case, "delivers", method, row.line)
                for test in names(row.cells.get("Tests", row.cells.get("Checks", ""))):
                    self.db.execute("INSERT OR IGNORE INTO item VALUES (?, 'test', '', ?, ?)", (test, self.file, row.line))
                    self.link(test, "belongs to", use_case, row.line)

    def history(self, text: str) -> None:
        try:
            entries = dc.parse_history(text)
        except dc.DioError as exc:
            if "YYYY-MM-DD" not in str(exc).split(" does not match ")[0]:
                self.problem(str(exc), 1)
            return
        for entry in entries:
            self.item(f"U-{entry.update:03d}", "update", entry.date, entry.line)
            self.link(f"U-{entry.update:03d}", "records", f"#{entry.commit}", entry.line)

    def sketchnote(self) -> None:
        svg = (self.repo / self.file).read_text(encoding="utf-8", errors="replace")
        name = self.file.rpartition("/")[2]
        if problem := sketchnote_problem(self.repo, self.file):
            self.problem(f"sketchnote {name} {problem}", 0)
        try:
            words = drawing_text(svg)
        except KnowledgeError:
            return
        title = words.partition("\n")[0]
        self.db.execute("INSERT INTO section VALUES (?, ?, ?, 0)", (f"Sketchnote: {title or name}", words, self.file))
        self.item(self.file, "sketchnote", title, 0)
        for source, _mark in read_record(svg)[0]:
            self.link(self.file, "drawn from", source, 0)
            for id_ in ID_RE.findall(source):
                self.link(self.file, "draws", id_, 0)

    def commits(self) -> None:
        self.file = "git"
        for message in read_commits(self.repo):
            first = message.strip().splitlines()[0]
            self.db.execute("INSERT INTO section VALUES (?, ?, 'git', 0)", (first, message))
            try:
                number, ids = dc.parse_message(message)
                body = dc.parse_body(message)
            except dc.DioError as exc:
                if first.startswith("#"):
                    self.problem(str(exc), 0)
                continue
            commit = f"#{number}"
            self.item(commit, "commit", dc.MESSAGE_RE.match(first)["summary"], 0)
            use_cases = [i for i in ids if i.startswith("UC-")]
            for id_ in ids:
                if "-" in id_:
                    self.link(commit, "serves", id_, 0)
            for key, rel in (("Fills", "fills"), ("Changes", "changes"), ("Passes", "passes")):
                for name in names(", ".join(body.get(key, []))):
                    if rel == "passes" and name.lower() == "all":
                        for use_case in use_cases:
                            for (test,) in self.db.execute("SELECT src FROM link WHERE rel = 'belongs to' AND dst = ?", (use_case,)).fetchall():
                                self.link(commit, rel, test, 0)
                    else:
                        self.link(commit, rel, name, 0)

    def tests(self) -> None:
        """Link test_<method>__<case> to its method, looking only at the methods of the test's use cases."""
        for test, file, line in self.db.execute("SELECT id, file, line FROM item WHERE kind = 'test'").fetchall():
            match = TEST_RE.match(test)
            if not match:
                continue
            wanted = match[1].replace("_", "").lower()
            scope = [r[0] for r in self.db.execute(
                """SELECT m.dst FROM link t JOIN link m ON m.src = t.dst AND m.rel = 'delivers'
                   WHERE t.src = :t AND t.rel = 'belongs to'
                   UNION SELECT c.dst FROM link t JOIN link s ON s.src = t.dst AND s.rel = 'has step'
                   JOIN link c ON c.src = s.dst AND c.rel = 'calls'
                   WHERE t.src = :t AND t.rel = 'belongs to' ORDER BY 1""", {"t": test})]
            plain = lambda name: name.replace("_", "").lower()  # noqa: E731
            found = [m for m in scope if plain(m.rpartition(".")[2]) == wanted or plain(m.replace(".", "")) == wanted]
            self.file = file
            if len(found) > 1:
                self.problem(f"{test} could test {' or '.join(found)}", line)
            elif found:
                self.link(test, "tests", found[0], line)

    def run(self) -> None:
        for path in tracked_files(self.repo, ".md"):
            self.file = path
            text = (self.repo / path).read_text(encoding="utf-8", errors="replace")
            for line, heading, lines in sections(text):
                title = HEADING_RE.match(heading)
                self.db.execute("INSERT INTO section VALUES (?, ?, ?, ?)", (title[1] if title else path, "\n".join(lines), path, line))
            if path in DIAGRAMS:
                self.diagrams(text)
            match = re.fullmatch(r"docs/sequence/(UC-\d{3,})\.md", path)
            if match and match[1] != "UC-000":
                self.sequence(text, match[1])
            elif path == "docs/requirements.md":
                self.requirements(text)
            elif path in ("docs/user-stories.md", "docs/use-cases.md", "docs/scenarios.md", "docs/decisions.md", "docs/queries.md", "docs/change-requests.md",
                          "docs/bugs.md", "BUGS.md", "docs/security/incidents.md"):
                self.id_sections(text)
            elif path == "docs/data-design.md":
                self.data_design(text)
            elif path == "docs/security/measures.md":
                self.design_table(text, "Measure", {"Check": "has no check"})
            elif path == "docs/monitoring.md":
                self.monitoring(text)
            elif path == "docs/runbooks.md":
                self.runbooks(text)
            elif path in ("docs/class-diagram.md", "docs/module-design.md"):
                self.class_diagram(text)
            elif path == "docs/traceability.md":
                self.traceability(text)
            elif path in ("docs/HISTORY.md", "HISTORY.md"):
                self.history(text)
        for self.file in tracked_files(self.repo, ".svg"):
            if SKETCH_RE.fullmatch(self.file):
                self.sketchnote()
        self.commits()
        self.tests()


def _git(repo: Path, *args: str) -> str | None:
    """Git's output, or None when this is not a git repository or has no commits."""
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return result.stdout if result.returncode == 0 else None


def tracked_files(repo: Path, ending: str) -> list[str]:
    listed = _git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed is None:
        paths = [p.relative_to(repo) for p in repo.rglob("*" + ending)]
        files = [p.as_posix() for p in paths if not any(part.startswith(".") or part == "node_modules" for part in p.parts)]
    else:
        files = [f for f in listed.split("\0") if f.endswith(ending)]
    return sorted({f for f in files if (repo / f).is_file()})


def read_commits(repo: Path) -> list[str]:
    log = _git(repo, "log", "-z", "--reverse", "--format=%B") or ""
    return [m for m in log.split("\0") if m.strip()]


def build(repo: Path) -> sqlite3.Connection:
    """Build .dio/knowledge.db from scratch and return a connection to it."""
    repo = Path(repo)
    folder = repo / ".dio"
    folder.mkdir(exist_ok=True)
    (folder / ".gitignore").write_text("*\n")
    path = folder / "knowledge.db"
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    try:
        db.executescript(SCHEMA)
    except sqlite3.OperationalError as exc:
        raise KnowledgeError(f"this Python's SQLite has no full-text search ({exc})") from exc
    db.execute("INSERT INTO about VALUES ('folder', ?)", (str(folder.resolve()),))
    Builder(repo, db).run()
    db.commit()
    return db


# --- answers -----------------------------------------------------------------


def search(db: sqlite3.Connection, words: str, limit: int = 10) -> list[Hit]:
    """Sections and commits containing every word (or its beginning); "quoted words" must stand together."""
    terms = [t.strip('"') for t in re.findall(r'"[^"]*"|[^\s"]+', words)]
    query = " ".join(f'"{t}"*' for t in terms if re.search(r"\w", t))
    if not query:
        return []
    rows = db.execute(
        """SELECT file, line, heading, snippet(section, 1, '', '', ' ... ', 16) FROM section
           WHERE section MATCH ? ORDER BY bm25(section, 5.0, 1.0) LIMIT ?""", (query, limit))
    return [Hit(file, line, heading, " ".join(snippet.split())) for file, line, heading, snippet in rows]


def resolve(db: sqlite3.Connection, name: str) -> tuple[str, str]:
    """Return (id, kind) for an exact name, a name in other letter case, or a method name without its class."""
    where = "kind NOT IN ('step', 'update')"
    for test in ("id = :n", "lower(id) = lower(:n)", "kind = 'method' AND id LIKE '%.' || :n"):
        found = db.execute(f"SELECT id, kind FROM item WHERE {where} AND {test} ORDER BY id", {"n": name}).fetchall()
        if len(found) > 1:
            raise KnowledgeError(f"{name} matches several items: {', '.join(f[0] for f in found)}")
        if found:
            return found[0]
    close = [r[0] for r in db.execute(f"SELECT id FROM item WHERE {where} AND instr(lower(id), lower(?)) ORDER BY id LIMIT 8", (name,))]
    raise KnowledgeError(f"no item named {name}" + (f"; did you mean {', '.join(close)}?" if close else ""))


def natural(text: str) -> list:
    return [(1, int(p), "") if p.isdigit() else (0, 0, p) for p in re.split(r"(\d+)", text) if p]


def impact(db: sqlite3.Connection, name: str) -> dict[str, list[tuple[str, str, str]]]:
    """Items a change to this one may affect, as {kind: [(id, title, where)]}.

    A requirement, story, use case or entity is followed down to methods and tests.
    A class, method or test is followed up to the use cases and requirements it serves.
    """
    start, kind = resolve(db, name)

    def out(items: set[str], *rels: str) -> set[str]:
        return _follow(items, "src", "dst", rels)

    def into(items: set[str], *rels: str) -> set[str]:
        return _follow(items, "dst", "src", rels)

    def _follow(items: set[str], a: str, b: str, rels: tuple[str, ...]) -> set[str]:
        marks = ",".join("?" * len(rels))
        return {r[0] for i in items for r in db.execute(f"SELECT {b} FROM link WHERE {a} = ? AND rel IN ({marks})", (i, *rels))}

    found: set[str] = set()
    if kind == "sketchnote":
        found |= out({start}, "draws")
    elif kind == "decision":
        requirements = out({start}, "answers")
        found |= requirements | into(requirements, "covers") | into({start}, "affects", "is about")
    elif kind in ("commit", "change request", "bug", "incident", "query"):
        found |= out({start}, "serves", "is about", "affects", "led to", "fills", "changes", "passes") | into({start}, "serves", "led to")
    elif kind in ("requirement", "story", "use case", "entity"):
        stories = into({start}, "covers")
        use_cases = {start} if kind == "use case" else stories | into(stories, "covers") | into({start}, "touches")
        use_cases = {u for u in use_cases if u.startswith("UC-")}
        methods = out(out(use_cases, "has step"), "calls") | out(use_cases, "delivers")
        found |= stories | use_cases | methods | into({start}, "answers") | into(methods, "has method") | into(use_cases, "belongs to", "serves", "draws")
        if kind == "use case":
            found |= out({start}, "covers", "touches")
    else:
        if kind == "class":
            methods = out({start}, "has method")
        else:
            methods = out({start}, "tests") if kind == "test" else {start}
        classes = into(methods, "has method") | ({start} if kind == "class" else set())
        use_cases = into(into(methods, "calls"), "has step") | into(methods, "delivers") | out({start}, "belongs to")
        found |= methods | classes | into(classes, *CLASS_LINKS) | use_cases | out(use_cases, "covers")
        found |= into(methods, "tests", "fills", "changes") | into(use_cases, "draws")

    groups: dict[str, list[tuple[str, str, str]]] = {}
    for id_ in sorted(found - {start}, key=natural):
        row = db.execute("SELECT kind, title, file, line FROM item WHERE id = ?", (id_,)).fetchone()
        if row and row[0] in KIND_ORDER:
            groups.setdefault(row[0], []).append((id_, row[1], place(row[2], row[3])))
    return {k: groups[k] for k in KIND_ORDER if k in groups}


def place(file: str, line: int) -> str:
    return f"{file}:{line}" if line else file


def find_gaps(db: sqlite3.Connection) -> list[tuple[str, str]]:
    """Return (message, where). An artifact is only called missing once its phase has begun."""
    found = [(m, place(f, n)) for m, f, n in db.execute("SELECT message, file, line FROM problem")]

    def add(sql: str, message: str) -> None:
        found.extend((message.format(*row), place(row[-2], row[-1])) for row in db.execute(sql))

    def begun(sql: str) -> bool:
        return db.execute(f"SELECT EXISTS ({sql})").fetchone()[0] == 1

    for src, dst, file, line in db.execute("SELECT src, dst, file, line FROM link ORDER BY rowid").fetchall():
        for id_ in (src, dst):
            if ID_RE.fullmatch(id_) and not db.execute("SELECT 1 FROM item WHERE id = ?", (id_,)).fetchone():
                found.append((f"{id_} is named but not defined", place(file, line)))

    uncovered = """SELECT id, file, line FROM item i WHERE kind = '{}'
        AND NOT EXISTS (SELECT 1 FROM link WHERE src = i.id AND rel = 'is')
        AND NOT EXISTS (SELECT 1 FROM link WHERE dst = i.id AND rel = 'covers' AND src LIKE '{}-%')
        AND NOT EXISTS (SELECT 1 FROM link WHERE dst = i.id AND (rel = 'answers' OR src IN (SELECT id FROM item WHERE file = 'docs/scenarios.md')))"""
    if begun("SELECT 1 FROM item WHERE kind = 'story'"):
        add(uncovered.format("requirement", "US"), "{0} is covered by no user story")
    if begun("SELECT 1 FROM item WHERE kind = 'use case'"):
        add(uncovered.format("story", "UC"), "{0} is covered by no use case")
    if begun("SELECT 1 FROM item WHERE file = 'docs/module-design.md'"):
        add("""SELECT id, file, line FROM item i WHERE kind = 'requirement'
            AND NOT EXISTS (SELECT 1 FROM link WHERE src = i.id AND rel = 'is')
            AND NOT EXISTS (SELECT 1 FROM link WHERE dst = i.id AND rel IN ('covers', 'answers'))""",
            "{0} is answered by no scenario, decision, measure or target")
    if begun("SELECT 1 FROM link WHERE dst = 'a runbook'"):
        add("""SELECT src, dst, file, line FROM link WHERE rel = 'has runbook'
               AND dst NOT IN (SELECT src FROM link WHERE dst = 'a runbook')""", "{0} names the runbook {1}, which is not in runbooks.md")
    if begun("SELECT 1 FROM item WHERE kind = 'entity'"):
        add("""SELECT src, dst, file, line FROM link WHERE rel = 'touches' AND dst NOT IN (SELECT id FROM item WHERE kind = 'entity')""",
            "{0} touches {1}, which is not in data-design.md")
    if begun("SELECT 1 FROM link WHERE rel = 'has step'"):
        add("""SELECT id, file, line FROM item WHERE kind = 'use case' AND file <> 'docs/scenarios.md'
               AND id NOT IN (SELECT src FROM link WHERE rel = 'has step')""", "{0} has no sequence diagram")
    if begun("SELECT 1 FROM item WHERE file = 'docs/module-design.md'"):
        add("""SELECT src, file, line FROM link WHERE dst = 'a sequence diagram'
               AND src NOT IN (SELECT src FROM link WHERE rel = 'has step')""", "{0} has a strict order but no sequence diagram")
    if begun("SELECT 1 FROM item WHERE kind = 'method'"):
        unknown = "SELECT src, dst, file, line FROM link WHERE rel {} AND dst NOT IN (SELECT id FROM item WHERE kind = 'method')"
        add(unknown.format("= 'calls'"), "{0} calls {1}, which is not in the method trace")
        add(unknown.format("= 'delivers'"), "traceability.md gives {0} {1}, which is not in the method trace")
        add(unknown.format("IN ('fills', 'changes')"), "{0} names {1}, which is not in the method trace")
        add("""SELECT src, file, line FROM link l WHERE rel = 'comes from'
               AND src NOT IN (SELECT dst FROM link WHERE rel = 'calls')
               AND (file <> 'docs/module-design.md' OR EXISTS (  -- a scenario without a sequence diagram has steps in words only
                   SELECT 1 FROM link d JOIN link s ON s.src = d.src AND s.rel = 'has step' WHERE d.rel = 'delivers' AND d.dst = l.src AND d.file = l.file))""",
            "{0} comes from no sequence step")
        add("""SELECT src, dst, file, line FROM link WHERE rel = 'has method'
               AND src NOT IN (SELECT id FROM item WHERE kind = 'class')""", "{0}, which has {1}, is not in the extracted classes")
    if begun("SELECT 1 FROM link WHERE rel = 'tests'"):
        add("SELECT id, file, line FROM item WHERE kind = 'method' AND id NOT IN (SELECT dst FROM link WHERE rel = 'tests')", "{0} has no test")
    add("""SELECT src, dst, file, line FROM link WHERE rel = 'passes'
           AND dst NOT IN (SELECT id FROM item WHERE kind = 'test')""", "{0} passes {1}, which is not in traceability.md")
    if begun("SELECT 1 FROM link WHERE rel = 'fills'"):
        add("""SELECT id, file, line FROM item WHERE kind = 'method'
               AND id NOT IN (SELECT dst FROM link WHERE rel = 'fills')""", "{0} is not filled in by any commit")
    if begun("SELECT 1 FROM item WHERE file = 'docs/module-design.md'"):
        both = begun("SELECT 1 FROM item WHERE file = 'docs/class-diagram.md'")
        words = {"the method trace": "the method or resource trace" if both else "the resource trace",
                 "the extracted classes": "the extracted classes or modules" if both else "the modules table"}
        for word, other in words.items():
            found = [(message.replace(word, other), where) for message, where in found]
    return list(dict.fromkeys(found))


def mind_map(db: sqlite3.Connection, name: str | None = None) -> dict:
    """A tree of {id, kind, label, children}: the whole project, one use case, or what another item is linked to."""

    def node(label: str, children: list[dict], id_: str = "", kind: str = "group") -> dict:
        return {"id": id_, "kind": kind, "label": label, "children": children}

    def leaf(id_: str, children: list[dict] | None = None) -> dict:
        row = db.execute("SELECT kind, title FROM item WHERE id = ?", (id_,)).fetchone()
        kind, title = row or ("unknown", "not defined")
        if kind in ("class", "method", "test", "entity"):
            title = ""
        planned = not db.execute("SELECT 1 FROM link WHERE src = ? AND rel = 'is'", (id_,)).fetchone()
        return node(f"{id_} {title}".strip() + ("" if planned else " (not planned)"), children or [], id_, kind)

    def ids(sql: str, *args: str) -> list[str]:
        return sorted({r[0] for r in db.execute(sql, args)}, key=natural)

    def covering(target: str, prefix: str) -> list[str]:
        return ids("SELECT src FROM link WHERE rel = 'covers' AND dst = ? AND src LIKE ?", target, prefix + "-%")

    def group(label: str, children: list[dict]) -> list[dict]:
        return [node(label, children)] if children else []

    def of_kind(kind: str) -> list[str]:
        return ids("SELECT id FROM item WHERE kind = ?", kind)

    if name is None:
        shown: set[str] = set()

        def story(id_: str) -> dict:
            use_cases = covering(id_, "UC")
            shown.update([id_, *use_cases])
            return leaf(id_, [leaf(u) for u in use_cases])

        scenarios = set(ids("SELECT id FROM item WHERE file = 'docs/scenarios.md'"))

        def answers(id_: str) -> list[dict]:
            """User stories, and the operational scenarios and decisions of a DevOps project."""
            found = [u for u in covering(id_, "UC") if u in scenarios] + ids("SELECT src FROM link WHERE rel = 'answers' AND dst = ? AND src LIKE 'ADR-%'", id_)
            shown.update(found)
            return [story(s) for s in covering(id_, "US")] + [leaf(i) for i in found]

        requirements = [leaf(r, answers(r)) for r in of_kind("requirement")]
        loose = [leaf(u) for u in of_kind("use case") if u not in shown and not ids(
            "SELECT dst FROM link WHERE src = ? AND rel = 'covers' AND dst LIKE 'US-%'", u)]
        loose += [story(s) for s in of_kind("story") if s not in shown]
        children = group("Requirements", requirements) + group("Not connected", loose)
        for kind, label in (("query", "Queries"), ("decision", "Decisions"), ("entity", "Data"), ("change request", "Change requests"), ("bug", "Bugs"), ("incident", "Incidents"), ("sketchnote", "Sketchnotes")):
            children += group(label, [leaf(i) for i in of_kind(kind)])
        return node("Project", children)

    start, kind = resolve(db, name)
    if kind != "use case":
        plural = {"entity": "Data", "class": "Classes", "story": "Stories"}
        groups = impact(db, start).items()
        return leaf(start, [node(plural.get(k, k.capitalize() + "s"), [leaf(i) for i, _t, _w in items]) for k, items in groups])

    tests = set(ids("SELECT src FROM link WHERE rel = 'belongs to' AND dst = ?", start))

    def method(id_: str) -> dict:
        return leaf(id_, [leaf(t) for t in ids("SELECT src FROM link WHERE rel = 'tests' AND dst = ?", id_) if t in tests])

    called: set[str] = set()
    steps = []
    for step in ids("SELECT dst FROM link WHERE src = ? AND rel = 'has step'", start):
        methods = ids("SELECT dst FROM link WHERE src = ? AND rel = 'calls'", step)
        called.update(methods)
        title = db.execute("SELECT title FROM item WHERE id = ?", (step,)).fetchone()[0]
        steps.append(node(f"{step.rpartition(' ')[2]} {title}", [method(m) for m in methods], step, "step"))
    others = [m for m in ids("SELECT dst FROM link WHERE src = ? AND rel = 'delivers'", start) if m not in called]
    linked = set(ids("SELECT src FROM link WHERE rel = 'tests'"))
    return leaf(start, [
        *group("Covers", [leaf(i) for i in ids("SELECT dst FROM link WHERE src = ? AND rel = 'covers'", start)]),
        *group("Sketchnotes", [leaf(i) for i in ids("SELECT src FROM link WHERE rel = 'draws' AND dst = ?", start)]),
        *group("Data", [leaf(i) for i in ids("SELECT dst FROM link WHERE src = ? AND rel = 'touches'", start)]),
        *group("Steps", steps),
        *group("Other methods", [method(m) for m in others]),
        *group("Other tests", [leaf(t) for t in sorted(tests - linked, key=natural)]),
        *group("Commits", [leaf(c) for c in ids("SELECT src FROM link WHERE rel = 'serves' AND dst = ? AND src LIKE '#%'", start)]),
    ])


def flashcards(db: sqlite3.Connection) -> list[Card]:
    rows = db.execute("SELECT id, deck, question, answer, item, file, line FROM card ORDER BY rowid")
    return [Card(*row[:5], place(row[5], row[6])) for row in rows]


def without_security(db: sqlite3.Connection) -> sqlite3.Connection:
    """A copy in memory without anything that came from docs/security/."""
    copy = sqlite3.connect(":memory:")
    db.backup(copy)
    drawn = [r[0] for r in copy.execute("SELECT src FROM link WHERE rel = 'drawn from' AND dst LIKE 'docs/security/%'")]
    for file in drawn:
        copy.execute("DELETE FROM link WHERE src = ?", (file,))
        for table in ("item", "problem", "section"):
            copy.execute(f"DELETE FROM {table} WHERE file = ?", (file,))
    copy.execute("""DELETE FROM link WHERE src IN (SELECT id FROM item WHERE file LIKE 'docs/security/%')
                    OR dst IN (SELECT id FROM item WHERE file LIKE 'docs/security/%')""")
    for table in ("item", "link", "problem", "card", "section"):
        copy.execute(f"DELETE FROM {table} WHERE file LIKE 'docs/security/%'")
    return copy


def database_folder(db: sqlite3.Connection) -> Path:
    return Path(db.execute("SELECT value FROM about WHERE name = 'folder'").fetchone()[0])


def page(db: sqlite3.Connection, name: str, security: bool = False) -> str:
    """One HTML page with search, mind map, flashcards and gaps, which loads nothing from the network."""
    if not security:
        db = without_security(db)
    items = {}
    for id_, kind, title, file, line in db.execute("SELECT * FROM item WHERE kind NOT IN ('step', 'update')").fetchall():
        affects = {k: [i for i, _title, _where in v] for k, v in impact(db, id_).items()}
        items[id_] = {"kind": kind, "title": title, "where": place(file, line), "affects": affects}
        if kind == "sketchnote":
            svg = (database_folder(db).parent / file).read_bytes()
            items[id_]["picture"] = "data:image/svg+xml;base64," + base64.b64encode(svg).decode()
    data = {
        "name": name,
        "items": items,
        "sections": [{"heading": h, "body": b, "file": f, "line": n} for h, b, f, n in db.execute("SELECT heading, body, file, line FROM section")],
        "overview": mind_map(db),
        "maps": {i: mind_map(db, i) for i, item in items.items() if item["kind"] == "use case"},
        "cards": [asdict(c) for c in flashcards(db)],
        "gaps": [{"gap": m, "where": w} for m, w in find_gaps(db)],
    }
    template = (Path(__file__).resolve().parent / "dio_view.html").read_text(encoding="utf-8")
    safe = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    before, after = template.split("{{data}}")
    return before.replace("{{name}}", html.escape(name)) + safe + after


def outline(node: dict, depth: int = 0) -> str:
    return "  " * depth + node["label"] + "\n" + "".join(outline(c, depth + 1) for c in node["children"])


# --- command line ------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".", help="project root (default: the current folder)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build", help="build the database only")
    p_search = commands.add_parser("search", help="find sections and commits")
    p_search.add_argument("words", nargs="+")
    p_search.add_argument("--limit", type=int, default=10)
    p_impact = commands.add_parser("impact", help="what a change to an item affects")
    p_impact.add_argument("item")
    p_gaps = commands.add_parser("gaps", help="what is missing")
    p_gaps.add_argument("--strict", action="store_true", help="exit with an error when there are gaps")
    p_map = commands.add_parser("map", help="mind map of the project or of one item")
    p_map.add_argument("item", nargs="?")
    p_cards = commands.add_parser("cards", help="flashcards made from the documents")
    p_cards.add_argument("--csv", action="store_true", help="print question, answer and deck as CSV")
    p_sketch = commands.add_parser("sketchnote", help="state of the sketchnotes, or record one's sources or approval")
    p_sketch.add_argument("file", nargs="?")
    change = p_sketch.add_mutually_exclusive_group()
    change.add_argument("--from", dest="sources", nargs="+", metavar="SOURCE", help="what it was drawn from; removes any approval")
    change.add_argument("--approved-by", metavar="NAME", help="record the developer's written approval")
    p_view = commands.add_parser("view", help="write everything as one offline page, .dio/knowledge.html")
    p_view.add_argument("--include-security", action="store_true", help="also include docs/security/")
    for sub in (p_search, p_impact, p_gaps, p_map, p_cards):
        sub.add_argument("--json", action="store_true", help="print JSON for tools and AI assistants")
    args = parser.parse_args(argv)

    try:
        if args.command == "sketchnote" and (args.sources or args.approved_by):
            repo = Path(args.repo)
            if not args.file or not SKETCH_RE.fullmatch(args.file) or not (repo / args.file).is_file():
                raise KnowledgeError("name an existing file such as docs/sketchnotes/UC-004.svg, seen from the project root")
            if args.sources:
                drawing_text((repo / args.file).read_text(encoding="utf-8"))
                record_sources(repo, args.file, args.sources)
            else:
                record_approval(repo, args.file, args.approved_by)
        db = build(Path(args.repo))
        if args.command == "build":
            for kind, count in db.execute("SELECT kind, count(*) FROM item GROUP BY kind ORDER BY kind"):
                print(f"{count:5} {kind}")
            print(f"wrote {Path(args.repo) / '.dio' / 'knowledge.db'}")
        elif args.command == "search":
            hits = search(db, " ".join(args.words), args.limit)
            if args.json:
                print(json.dumps([asdict(h) for h in hits], ensure_ascii=False, indent=1))
            else:
                for hit in hits:
                    print(f"{place(hit.file, hit.line)}  {hit.heading}\n    {hit.snippet}")
                if not hits:
                    print("nothing found")
        elif args.command == "impact":
            groups = impact(db, args.item)
            if args.json:
                print(json.dumps({k: [{"id": i, "title": t, "where": w} for i, t, w in v] for k, v in groups.items()}, ensure_ascii=False, indent=1))
            else:
                for kind, items in groups.items():
                    print(f"{kind}:")
                    for id_, title, where in items:
                        label = title if kind == "method" else f"{id_}  {title}".rstrip()
                        print(f"  {label}  ({where})")
                if not groups:
                    print(f"nothing is linked to {args.item}")
        elif args.command == "map":
            tree = mind_map(db, args.item)
            print(json.dumps(tree, ensure_ascii=False, indent=1) if args.json else outline(tree), end="\n" if args.json else "")
        elif args.command == "cards":
            cards = flashcards(db)
            if args.csv:
                csv.writer(sys.stdout, lineterminator="\n").writerows((c.question, c.answer, c.deck) for c in cards)
            elif args.json:
                print(json.dumps([asdict(c) for c in cards], ensure_ascii=False, indent=1))
            else:
                for c in cards:
                    print(f"Q: {c.question}\nA: {c.answer}\n   ({c.where})\n")
                print(f"{len(cards)} card{'' if len(cards) == 1 else 's'}")
        elif args.command == "sketchnote":
            files = [r[0] for r in db.execute("SELECT id FROM item WHERE kind = 'sketchnote' ORDER BY id")]
            broken = [r[0] for r in db.execute("SELECT file FROM problem WHERE message LIKE 'sketchnote % cannot be used%'")]
            for file in sorted({*files, *broken}):
                if args.file in (None, file):
                    print(f"{file}  {sketchnote_problem(Path(args.repo), file) or 'approved and up to date'}")
            if not files and not broken:
                print("no sketchnotes in docs/sketchnotes/")
        elif args.command == "view":
            repo = Path(args.repo).resolve()
            path = repo / ".dio" / "knowledge.html"
            path.write_text(page(db, repo.name, args.include_security), encoding="utf-8")
            print(f"wrote {path}")
            print("docs/security/ is included" if args.include_security else "docs/security/ is left out; add --include-security to include it")
        else:
            gaps = find_gaps(db)
            if args.json:
                print(json.dumps([{"gap": m, "where": w} for m, w in gaps], ensure_ascii=False, indent=1))
            else:
                for message, where in gaps:
                    print(f"GAP: {message}  ({where})")
                print(f"{len(gaps)} gap{'' if len(gaps) == 1 else 's'}")
            return 1 if gaps and args.strict else 0
    except KnowledgeError as exc:
        print(f"DIO: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
