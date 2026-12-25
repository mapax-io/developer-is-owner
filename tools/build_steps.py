#!/usr/bin/env python3
"""Generate the playbooks spec/steps.md and spec/devops-steps.md, and validate their specs.

    python tools/build_steps.py           # write both playbooks
    python tools/build_steps.py --check   # fail if a playbook is out of date or a spec is invalid

spec/dio.json is the single source of truth for the machine-readable DIO
pipeline. spec/devops.json holds what is different for DevOps projects and takes
the rest from dio.json, the file it "extends". The playbooks are their plain-text
rendering for models and people. Never edit a playbook by hand.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAYBOOKS = {"dio.json": "steps.md", "devops.json": "devops-steps.md"}  # spec: playbook, both in spec/

VERSION_RE = re.compile(r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PHASE_KEYS = ("id", "order", "name", "goal", "inputs", "steps", "outputs", "standards", "exit_criteria", "gate")


def load(name: str = "dio.json", root: Path = ROOT) -> dict:
    """Read a spec. One that extends another takes from it every key and method it does not define."""
    spec = json.loads((root / "spec" / name).read_text(encoding="utf-8"))
    if "extends" not in spec:
        return spec
    base = load(spec.pop("extends"), root)
    return {**base, **spec, "methods": {**base["methods"], **spec.get("methods", {})}}


def validate(spec: dict, root: Path = ROOT) -> list[str]:
    """Return a list of problems; empty means the spec is valid."""
    errors: list[str] = []
    for key in ("name", "version", "update", "summary", "how_to_use", "rules", "roles", "ids", "standards", "phases", "gates", "methods"):
        if key not in spec:
            errors.append(f"missing top-level key: {key}")
    if errors:
        return errors

    if not VERSION_RE.match(spec["version"]):
        errors.append(f"version {spec['version']!r} is not a release version such as v1.0.0")

    catalog = {s["id"] for s in spec["standards"]}
    gate_ids = {g["id"] for g in spec["gates"]}
    phase_ids = {p["id"] for p in spec["phases"]}

    def check_refs(where: str, refs: list[dict]) -> None:
        for ref in refs:
            for k in ("standard", "control", "apply"):
                if not ref.get(k):
                    errors.append(f"{where}: standard entry missing {k}")
            if ref.get("standard") not in catalog:
                errors.append(f"{where}: unknown standard {ref.get('standard')!r}")

    orders = []
    for phase in spec["phases"]:
        pid = phase.get("id", "?")
        for k in PHASE_KEYS:
            if k not in phase:
                errors.append(f"{pid}: missing key {k}")
        orders.append(phase.get("order"))
        if phase.get("gate") is not None and phase["gate"] not in gate_ids:
            errors.append(f"{pid}: unknown gate {phase['gate']!r}")
        for out in phase.get("outputs", []):
            tpl = out.get("template")
            if tpl and not (root / tpl).exists():
                errors.append(f"{pid}: template not found: {tpl}")
        check_refs(pid, phase.get("standards", []))
        if not phase.get("standards"):
            errors.append(f"{pid}: no standards listed")
    if orders != list(range(1, len(orders) + 1)):
        errors.append(f"phase order must be 1..n in sequence, got {orders}")

    for gate in spec["gates"]:
        if gate.get("after") not in phase_ids:
            errors.append(f"{gate.get('id')}: after unknown phase {gate.get('after')!r}")
        gate_of_phase = next((p.get("gate") for p in spec["phases"] if p["id"] == gate.get("after")), None)
        if gate_of_phase != gate.get("id"):
            errors.append(f"{gate.get('id')}: phase {gate.get('after')} does not name this gate")
        if gate.get("approver") != "developer":
            errors.append(f"{gate.get('id')}: approver must be developer")

    for i, row in enumerate(spec["methods"].get("update", {}).get("commit_order", []), 1):
        for k in ("commits", "ids", "says"):
            if not row.get(k):
                errors.append(f"commit order row {i}: missing {k}")

    for name, method in spec["methods"].items():
        check_refs(f"method {name}", method.get("standards", []))
    return errors


def _bullets(items: list[str]) -> list[str]:
    return [f"- {x}" for x in items]


def render(spec: dict, source: str = "dio.json") -> str:
    names = {s["id"]: s["name"] for s in spec["standards"]}
    gates = {g["id"]: g for g in spec["gates"]}
    out: list[str] = [
        f"# {spec['name']} ({spec['short_name']}): step-by-step playbook",
        "",
        f"<!-- Generated from spec/{source} by tools/build_steps.py. Do not edit by hand. -->",
        "",
        f"**Version:** {spec['version']} · {spec['update']}",
        "",
        f"> {spec['summary']}",
        "",
        "This file is written for AI models and people alike. Each phase lists what to read, what to do,",
        "what to produce, which standard controls apply at that step, and what must be true before the gate.",
        f"The same content is in [{source}]({source}) for tools."
        + (" What that file does not define comes from [dio.json](dio.json)." if source != "dio.json" else ""),
        "",
        "## How to use this playbook",
        "",
    ]
    out += [f"{i}. {x}" for i, x in enumerate(spec["how_to_use"], 1)]
    out += ["", "## Rules", "", "Always:", ""] + _bullets(spec["rules"]["always"])
    out += ["", "Never:", ""] + _bullets(spec["rules"]["never"])
    out += ["", "## Roles", "", "| Role | Does | Never |", "|---|---|---|"]
    out += [f"| {r['name']} | {r['does']} | {r['never']} |" for r in spec["roles"]]
    out += ["", "## IDs", "", "| Artifact | Format | Where |", "|---|---|---|"]
    out += [f"| {i['artifact']} | `{i['format']}` | `{i['file']}` |" for i in spec["ids"]]
    out += ["", "## Pipeline at a glance", "", "| # | Phase | Gate after | Standards applied |", "|---|---|---|---|"]
    for p in spec["phases"]:
        stds = ", ".join(dict.fromkeys(s["standard"] for s in p["standards"]))
        out.append(f"| {p['id']} | {p['name']} | {p['gate'] or '-'} | {stds} |")

    for p in spec["phases"]:
        out += ["", f"## {p['id']} · {p['name']}", "", f"**Goal:** {p['goal']}", "", "**Read first:**", ""]
        out += _bullets(p["inputs"])
        out += ["", "**Do:**", ""]
        out += [f"{i}. {s}" for i, s in enumerate(p["steps"], 1)]
        out += ["", "**Produce:**", ""]
        for o in p["outputs"]:
            tpl = f" (template: [{o['template']}](../{o['template']}))" if o.get("template") else ""
            out.append(f"- `{o['file']}`{tpl}")
        out += ["", "**Standards at this step:**", "", "| Standard | Control | What to do |", "|---|---|---|"]
        out += [f"| {names[s['standard']]} | {s['control']} | {s['apply']} |" for s in p["standards"]]
        out += ["", "**Exit criteria:**", ""] + _bullets(p["exit_criteria"])
        if p["gate"]:
            g = gates[p["gate"]]
            out += ["", f"**Gate {g['id']}:** stop and ask the developer to approve. The developer checks:", ""]
            out += _bullets(g["checks"])
            out += ["", "Do not start the next phase until the approval is recorded in `docs/HISTORY.md`."]

    titles = {"update": "Update method (every change)", "change_request": "Change request method", "bug": "Bug method",
              "knowledge": "Project knowledge (search, impact, gaps, mind map, flashcards, sketchnotes)"}
    for key, m in spec["methods"].items():
        out += ["", f"## {titles.get(key, key)}", "", f"**When:** {m['when']}", ""]
        out += [f"{i}. {s}" for i, s in enumerate(m["steps"], 1)]
        if "commit_format" in m:
            out += ["", f"Commit message: `{m['commit_format']}`", "", f"History heading: `{m['history_heading_format']}`"]
        if "commit_order" in m:
            out += ["", "**Commit order:**", "", "| Order | Commits | IDs | The commit says |", "|---|---|---|---|"]
            out += [f"| {i} | {c['commits']} | `{c['ids']}` | {c['says']} |" for i, c in enumerate(m["commit_order"], 1)]
        out += ["", "| Standard | Control | What to do |", "|---|---|---|"]
        out += [f"| {names[s['standard']]} | {s['control']} | {s['apply']} |" for s in m["standards"]]

    if both := spec.get("combined"):
        out += ["", "## Software and infrastructure together", "", f"**When:** {both['when']}", "", "| Gate | Application | Infrastructure |", "|---|---|---|"]
        out += [f"| {g['gate']} | {g['application']} | {g['infrastructure']} |" for g in both["gates"]]
        out += [""] + _bullets(both["rules"])

    out += ["", "## Standards catalog", "", "| ID | Standard |", "|---|---|"]
    out += [f"| `{s['id']}` | [{s['name']}]({s['url']}) |" for s in spec["standards"]]
    out += ["", "Say the work is aligned with these standards and has an evidence pack. Never say certified.", ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail if a playbook is stale or a spec is invalid")
    args = ap.parse_args(argv)

    for source, name in PLAYBOOKS.items():
        spec = load(source)
        errors = validate(spec)
        if errors:
            print(f"spec/{source} is invalid:", *errors, sep="\n  ")
            return 1
        path, text = ROOT / "spec" / name, render(spec, source)
        if not args.check:
            path.write_text(text, encoding="utf-8")
            print(f"wrote spec/{name}")
        elif not path.exists() or path.read_text(encoding="utf-8") != text:
            print(f"spec/{name} is out of date. Run: python tools/build_steps.py")
            return 1
        else:
            print(f"spec/{source} OK, {name} up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
