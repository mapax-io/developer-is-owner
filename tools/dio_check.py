#!/usr/bin/env python3
"""Developer is Owner (DIO) checker.

Checks the rules of the DIO update method:

* the commit message has the form ``#<N> [<IDs>] <summary>``
  where IDs are ``DESIGN``, ``INFRA`` or a comma-separated list of UC/CR/BUG/INC IDs;
* a commit that names a use case has ``Fills:``, ``Changes:`` and ``Passes:`` lines in
  its body, listing methods, methods and tests, or ``none``;
* a commit names one use case, unless it carries a CR, BUG or INC ID or touches no method;
* once a commit has filled or changed a method, every later commit names a use case;
* the commit number is the highest number on the base branch + 1;
* the history file has its newest entry at the top, naming that commit number,
  and update numbers and commit numbers never repeat or go backwards;
* the commit changes the history file.

Usage:
    python tools/dio_check.py                    # check HEAD
    python tools/dio_check.py --base origin/main # also check numbering against base
    python tools/dio_check.py --message-file .git/COMMIT_EDITMSG  # commit-msg hook
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ID = r"(?:UC|CR|BUG|INC)-\d{3,}"
MESSAGE_RE = re.compile(rf"^#(?P<num>[1-9]\d*) \[(?P<ids>DESIGN|INFRA|{ID}(?:, {ID})*)\] (?P<summary>\S.*)$")
HISTORY_RE = re.compile(r"^## U-(?P<u>\d{3,}) · (?P<date>\d{4}-\d{2}-\d{2}) · Commit #(?P<commit>[1-9]\d*)\s*$")
NUMBER_RE = re.compile(r"^#([1-9]\d*) ")
BODY_LINES = ("Fills", "Changes", "Passes")


@dataclass(frozen=True)
class HistoryEntry:
    update: int
    date: str
    commit: int
    line: int


class DioError(Exception):
    """A broken DIO rule."""


def parse_message(message: str) -> tuple[int, list[str]]:
    """Return (commit number, IDs) from a commit message's first line."""
    first = message.strip().splitlines()[0] if message.strip() else ""
    match = MESSAGE_RE.match(first)
    if not match:
        raise DioError(
            f"commit message {first!r} does not match '#<N> [UC-001] summary' "
            "or '#<N> [DESIGN] summary' or '#<N> [INFRA] summary'"
        )
    return int(match["num"]), match["ids"].split(", ")


def names_use_case(ids: list[str]) -> bool:
    return any(i.startswith("UC-") for i in ids)


def parse_body(message: str) -> dict[str, list[str]]:
    """Return {"Fills": [...], "Changes": [...], "Passes": [...]} for the lines present; "none" gives an empty list."""
    found: dict[str, list[str]] = {}
    for line in message.splitlines()[1:]:
        key, sep, value = line.partition(":")
        if not sep or key not in BODY_LINES:
            continue
        names = [n.strip() for n in value.split(",") if n.strip()]
        if not names or value.strip().startswith("<"):
            raise DioError(f"'{key}:' line must list names or say 'none'")
        found.setdefault(key, []).extend(n for n in names if n.lower() != "none")
    return found


def touches_methods(body: dict[str, list[str]]) -> bool:
    return bool(body.get("Fills") or body.get("Changes"))


def check_body(message: str, ids: list[str]) -> None:
    """A use case commit names one use case, its methods and the tests that now pass."""
    if not names_use_case(ids):
        return
    body = parse_body(message)
    missing = [f"'{key}:'" for key in BODY_LINES if key not in body]
    if missing:
        raise DioError(f"commit names a use case but its body has no {' or '.join(missing)} line (list names or 'none')")
    if len(ids) > 1 and all(i.startswith("UC-") for i in ids) and touches_methods(body):
        raise DioError(f"[{', '.join(ids)}] names several use cases; commit one use case at a time")


def implementation_started(messages: list[str]) -> bool:
    """True when an earlier use case commit filled or changed a method."""
    for message in messages:
        try:
            _num, ids = parse_message(message)
            if names_use_case(ids) and touches_methods(parse_body(message)):
                return True
        except DioError:
            continue  # not a DIO commit, such as a merge
    return False


def check_order(ids: list[str], earlier_messages: list[str]) -> None:
    """After implementation starts, DESIGN, INFRA and other commits without a use case are out of order."""
    if not names_use_case(ids) and implementation_started(earlier_messages):
        raise DioError(f"[{', '.join(ids)}] names no use case; after methods are filled in, every commit names at least one")


def parse_history(text: str) -> list[HistoryEntry]:
    """Return history entries in file order, skipping fenced code blocks."""
    entries: list[HistoryEntry] = []
    in_fence = False
    for i, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not line.startswith("## U-"):
            continue
        match = HISTORY_RE.match(line)
        if not match:
            raise DioError(f"history line {i} {line!r} does not match '## U-001 · YYYY-MM-DD · Commit #1'")
        entries.append(HistoryEntry(int(match["u"]), match["date"], int(match["commit"]), i))
    return entries


def check_history(entries: list[HistoryEntry]) -> None:
    """Newest first; update numbers fall by exactly 1; commit numbers strictly fall."""
    if not entries:
        raise DioError("history has no entries")
    for newer, older in zip(entries, entries[1:]):
        if newer.update != older.update + 1:
            raise DioError(
                f"history line {newer.line}: U-{newer.update:03d} must follow U-{older.update:03d} "
                f"as U-{older.update + 1:03d}"
            )
        if newer.commit <= older.commit:
            raise DioError(
                f"history line {newer.line}: commit #{newer.commit} must be greater than #{older.commit}"
            )
    if entries[-1].update != 1:
        raise DioError(f"history's oldest entry is U-{entries[-1].update:03d}, expected U-001")


def check_top_entry(entries: list[HistoryEntry], commit: int) -> None:
    if entries[0].commit != commit:
        raise DioError(f"newest history entry U-{entries[0].update:03d} names commit #{entries[0].commit}, expected #{commit}")


def max_commit_number(messages: list[str]) -> int:
    numbers = [int(m.group(1)) for msg in messages if (m := NUMBER_RE.match(msg))]
    return max(numbers, default=0)


def check_next_number(commit: int, base_messages: list[str]) -> None:
    expected = max_commit_number(base_messages) + 1
    if commit != expected:
        raise DioError(f"commit number #{commit} should be #{expected} (highest on base + 1)")


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def earlier_messages(repo: Path, message_file: bool) -> list[str]:
    """Full messages of the commits before the one being checked."""
    commits = _git(repo, "rev-list", "--all", "--max-count=1").strip()
    if not commits:
        return []  # first commit of a new repository
    log = _git(repo, "log", "-z", "--format=%B", *([] if message_file else ["--skip=1"]))
    return [m for m in log.split("\0") if m.strip()]


def find_history(repo: Path, explicit: str | None) -> Path:
    if explicit:
        return repo / explicit
    for candidate in ("docs/HISTORY.md", "HISTORY.md"):
        if (repo / candidate).exists():
            return repo / candidate
    raise DioError("no docs/HISTORY.md or HISTORY.md found")


def run(argv: list[str] | None = None) -> list[str]:
    """Run all checks; return a list of problems (empty when all pass)."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--history", help="history file path relative to repo")
    parser.add_argument("--message-file", help="check this message instead of HEAD's (commit-msg hook)")
    parser.add_argument("--base", help="base ref (e.g. origin/main) to check the commit number against")
    args = parser.parse_args(argv)
    repo = Path(args.repo)
    problems: list[str] = []

    try:
        message = Path(args.message_file).read_text() if args.message_file else _git(repo, "log", "-1", "--format=%B")
        commit, ids = parse_message(message)
    except DioError as exc:
        return [str(exc)]

    for check in (
        lambda: check_body(message, ids),
        lambda: check_order(ids, earlier_messages(repo, bool(args.message_file))),
    ):
        try:
            check()
        except DioError as exc:
            problems.append(str(exc))

    try:
        history = find_history(repo, args.history)
        entries = parse_history(history.read_text())
        check_history(entries)
        check_top_entry(entries, commit)
    except DioError as exc:
        problems.append(str(exc))

    if not args.message_file:
        changed = _git(repo, "show", "--name-only", "--format=", "HEAD").split()
        rel = str(history.relative_to(repo)) if "history" in locals() else ""
        if rel and rel not in changed:
            problems.append(f"HEAD does not change {rel}; every update adds a history entry")

    if args.base:
        base_messages = _git(repo, "log", "--format=%s", args.base).splitlines()
        try:
            check_next_number(commit, base_messages)
        except DioError as exc:
            problems.append(str(exc))
    return problems


def main() -> int:
    problems = run()
    for p in problems:
        print(f"DIO: {p}", file=sys.stderr)
    if not problems:
        print("DIO: all checks passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
