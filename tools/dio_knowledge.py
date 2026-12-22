#!/usr/bin/env python3
"""Developer is Owner (DIO) project knowledge: search, impact and gaps.

Reads the approved Markdown documents and the commit messages, and builds one
SQLite file, ``.dio/knowledge.db``, holding every item, the links between items
and a full-text index. The file is generated on every run and ignored by git:
the documents stay the source of truth, and deleting it loses nothing.

Usage:
    python tools/dio_knowledge.py build                 # build the database only
    python tools/dio_knowledge.py search restore backup # find sections and commits
    python tools/dio_knowledge.py impact UC-004         # what a change to this item affects
    python tools/dio_knowledge.py gaps                  # what is missing; --strict fails if anything is

An item is an ID (REQ-001, UC-004, #27), a class, a method (ISearchService.search),
an entity or a test. Items are read only from docs/ (and a root HISTORY.md or
BUGS.md); every other Markdown file git knows is searchable. Needs dio_check.py
beside it and nothing outside Python's standard library.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import dio_check as dc

ID = r"(?:REQ|US|UC|Q|CR|BUG|INC)-\d{3,}"
ID_RE = re.compile(rf"\b{ID}\b")
ID_HEADING_RE = re.compile(rf"^#{{1,6}} ({ID})\b[: ]*(.*)$")
HEADING_RE = re.compile(r"^#{1,6} +(.*)$")
FIELD_RE = re.compile(r"^(?:- )?\*\*(.+?):?\*\*:?\s*(.*)$")
PARTICIPANT_RE = re.compile(r"^\s*(?:create )?(participant|actor) (\S+)(?: as (.+?))?\s*$")
MESSAGE_RE = re.compile(r"^\s*(\w+)\s*(--?>>?|--?x|--?\))\s*[+-]?(\w+)\s*:\s*(.+?)\s*$")
TEST_RE = re.compile(r"^test_(.+?)__")

KINDS = {"REQ": "requirement", "US": "story", "UC": "use case", "Q": "query", "CR": "change request", "BUG": "bug", "INC": "incident"}
KIND_ORDER = ("requirement", "story", "use case", "entity", "class", "method", "test", "change request", "bug", "incident", "commit")
CLASS_LINKS = ("uses", "depends on", "realizes", "creates", "inherits")

SCHEMA = """
CREATE TABLE item (id TEXT PRIMARY KEY, kind TEXT, title TEXT, file TEXT, line INTEGER);
CREATE TABLE link (src TEXT, rel TEXT, dst TEXT, file TEXT, line INTEGER, UNIQUE (src, rel, dst));
CREATE INDEX link_dst ON link (dst, rel);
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

    def targets(self, src: str, rel: str) -> list[str]:
        return [r[0] for r in self.db.execute("SELECT dst FROM link WHERE src = ? AND rel = ? ORDER BY rowid", (src, rel))]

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

    def id_sections(self, text: str) -> None:
        """Stories, use cases, queries, change requests, bugs and incidents: one '## ID: title' section each."""
        fields = {"Covers": "covers", "About": "is about", "Impact": "affects", "Use case": "is about", "Follow-up": "led to"}
        for start, heading, lines in sections(text):
            match = ID_HEADING_RE.match(heading)
            if not match or match[2].startswith("<") or any("YYYY-MM-DD" in line for line in lines):
                continue  # not an ID, or an unedited template section
            id_ = match[1]
            self.item(id_, KINDS[id_.split("-")[0]], match[2].strip(), start)
            for number, line in enumerate(lines, start):
                field = FIELD_RE.match(line.strip())
                if not field:
                    continue
                if field[1] in fields:
                    for target in ID_RE.findall(field[2]):
                        self.link(id_, fields[field[1]], target, number)
                elif field[1] == "Data touched":
                    for entity in names(field[2]):
                        if not is_placeholder(entity):
                            self.link(id_, "touches", entity, number)

    def data_design(self, text: str) -> None:
        in_specs = False
        for start, heading, _lines in sections(text):
            if heading.startswith("## "):
                in_specs = heading == "## Entity specs"
            elif in_specs and heading.startswith("### ") and heading != "### entity_a":
                self.item(heading[4:].strip(" `"), "entity", "", start)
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

    def class_diagram(self, text: str) -> None:
        if "UC-000" in text:
            return  # unedited template
        for row in self.rows(text, "Class"):
            source, why = row.cells.get("Source", ""), row.cells.get("Justification (developer)", "")
            for name in names(row.cells["Class"]):
                self.item(name, "class", row.cells.get("Kind", ""), row.line)
                if not source.startswith("UC-") and (is_placeholder(why) or why.lower() in ("not needed", "-", "none")):
                    self.problem(f"{name} has no justification from the developer", row.line)
        for row in self.rows(text, "From class"):
            for src in names(row.cells["From class"]):
                for dst in names(row.cells.get("To class", "")):
                    self.link(src, row.cells.get("Relation", ""), dst, row.line)
        for row in self.rows(text, "Method"):
            method = first_name(row.cells["Method"])
            if "." not in method:
                self.problem(f"{row.cells['Method']!r} is not a method such as ISearchService.search(query: str)", row.line)
                continue
            self.item(method, "method", row.cells["Method"], row.line)
            self.link(method.rpartition(".")[0], "has method", method, row.line)
            if row.cells.get("From", "").startswith("UC-"):
                self.link(method, "comes from", "a sequence step", row.line)

    def traceability(self, text: str) -> None:
        for row in self.rows(text, "REQ"):
            for use_case in ID_RE.findall(row.cells.get("UC", "")):
                for method in names(row.cells.get("Methods", "")):
                    self.link(use_case, "delivers", method, row.line)
                for test in names(row.cells.get("Tests", "")):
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
        for path in markdown_files(self.repo):
            self.file = path
            text = (self.repo / path).read_text(encoding="utf-8", errors="replace")
            for line, heading, lines in sections(text):
                title = HEADING_RE.match(heading)
                self.db.execute("INSERT INTO section VALUES (?, ?, ?, ?)", (title[1] if title else path, "\n".join(lines), path, line))
            match = re.fullmatch(r"docs/sequence/(UC-\d{3,})\.md", path)
            if match and match[1] != "UC-000":
                self.sequence(text, match[1])
            elif path == "docs/requirements.md":
                self.requirements(text)
            elif path in ("docs/user-stories.md", "docs/use-cases.md", "docs/queries.md", "docs/change-requests.md",
                          "docs/bugs.md", "BUGS.md", "docs/security/incidents.md"):
                self.id_sections(text)
            elif path == "docs/data-design.md":
                self.data_design(text)
            elif path == "docs/class-diagram.md":
                self.class_diagram(text)
            elif path == "docs/traceability.md":
                self.traceability(text)
            elif path in ("docs/HISTORY.md", "HISTORY.md"):
                self.history(text)
        self.commits()
        self.tests()


def _git(repo: Path, *args: str) -> str | None:
    """Git's output, or None when this is not a git repository or has no commits."""
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return result.stdout if result.returncode == 0 else None


def markdown_files(repo: Path) -> list[str]:
    listed = _git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if listed is None:
        paths = [p.relative_to(repo) for p in repo.rglob("*.md")]
        files = [p.as_posix() for p in paths if not any(part.startswith(".") or part == "node_modules" for part in p.parts)]
    else:
        files = [f for f in listed.split("\0") if f.endswith(".md")]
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
    if kind in ("commit", "change request", "bug", "incident", "query"):
        found |= out({start}, "serves", "is about", "affects", "led to", "fills", "changes", "passes") | into({start}, "serves", "led to")
    elif kind in ("requirement", "story", "use case", "entity"):
        stories = into({start}, "covers")
        use_cases = {start} if kind == "use case" else stories | into(stories, "covers") | into({start}, "touches")
        use_cases = {u for u in use_cases if u.startswith("UC-")}
        methods = out(out(use_cases, "has step"), "calls") | out(use_cases, "delivers")
        found |= stories | use_cases | methods | into(methods, "has method") | into(use_cases, "belongs to", "serves")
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
        found |= into(methods, "tests", "fills", "changes")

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
        AND NOT EXISTS (SELECT 1 FROM link WHERE dst = i.id AND rel = 'covers' AND src LIKE '{}-%')"""
    if begun("SELECT 1 FROM item WHERE kind = 'story'"):
        add(uncovered.format("requirement", "US"), "{0} is covered by no user story")
    if begun("SELECT 1 FROM item WHERE kind = 'use case'"):
        add(uncovered.format("story", "UC"), "{0} is covered by no use case")
    if begun("SELECT 1 FROM item WHERE kind = 'entity'"):
        add("""SELECT src, dst, file, line FROM link WHERE rel = 'touches' AND dst NOT IN (SELECT id FROM item WHERE kind = 'entity')""",
            "{0} touches {1}, which is not in data-design.md")
    if begun("SELECT 1 FROM link WHERE rel = 'has step'"):
        add("SELECT id, file, line FROM item WHERE kind = 'use case' AND id NOT IN (SELECT src FROM link WHERE rel = 'has step')",
            "{0} has no sequence diagram")
    if begun("SELECT 1 FROM item WHERE kind = 'method'"):
        unknown = "SELECT src, dst, file, line FROM link WHERE rel {} AND dst NOT IN (SELECT id FROM item WHERE kind = 'method')"
        add(unknown.format("= 'calls'"), "{0} calls {1}, which is not in the method trace")
        add(unknown.format("= 'delivers'"), "traceability.md gives {0} {1}, which is not in the method trace")
        add(unknown.format("IN ('fills', 'changes')"), "{0} names {1}, which is not in the method trace")
        add("""SELECT src, file, line FROM link WHERE rel = 'comes from'
               AND src NOT IN (SELECT dst FROM link WHERE rel = 'calls')""", "{0} comes from no sequence step")
        add("""SELECT src, dst, file, line FROM link WHERE rel = 'has method'
               AND src NOT IN (SELECT id FROM item WHERE kind = 'class')""", "{0}, which has {1}, is not in the extracted classes")
    if begun("SELECT 1 FROM link WHERE rel = 'tests'"):
        add("SELECT id, file, line FROM item WHERE kind = 'method' AND id NOT IN (SELECT dst FROM link WHERE rel = 'tests')", "{0} has no test")
    add("""SELECT src, dst, file, line FROM link WHERE rel = 'passes'
           AND dst NOT IN (SELECT id FROM item WHERE kind = 'test')""", "{0} passes {1}, which is not in traceability.md")
    if begun("SELECT 1 FROM link WHERE rel = 'fills'"):
        add("""SELECT id, file, line FROM item WHERE kind = 'method'
               AND id NOT IN (SELECT dst FROM link WHERE rel = 'fills')""", "{0} is not filled in by any commit")
    return list(dict.fromkeys(found))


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
    for sub in (p_search, p_impact, p_gaps):
        sub.add_argument("--json", action="store_true", help="print JSON for tools and AI assistants")
    args = parser.parse_args(argv)

    try:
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
