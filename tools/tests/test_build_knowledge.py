import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import build_knowledge as bk  # noqa: E402

SPEC = json.loads((ROOT / "spec" / "dio.json").read_text(encoding="utf-8"))
DEVOPS = bk.build_steps.load("devops.json")
DATA = bk.collect(ROOT)


def walk(node):
    yield node
    for child in node.get("children", []):
        yield from walk(child)


def test_knowledge_json_is_up_to_date():
    assert (ROOT / "spec" / "knowledge.json").read_text(encoding="utf-8") == bk.render(DATA)


def test_map_goes_from_phase_to_gate_documents_and_standards():
    phases = DATA["map"]["children"][0]["children"]
    assert [p["label"].split(" ")[0] for p in phases] == [p["id"] for p in SPEC["phases"]]
    assert [p["label"] for p in DATA["map"]["children"][1]["children"]] == [f"{p['id']} {p['name']}" for p in DEVOPS["phases"]]
    class_diagram = phases[6]
    assert [c["label"] for c in class_diagram["children"]] == ["Gate G4", "Documents", "Standards"]
    gate, documents, _standards = class_diagram["children"]
    assert [c["label"] for c in gate["children"]] == next(g["checks"] for g in SPEC["gates"] if g["id"] == "G4")
    assert {"label": "docs/class-diagram.md", "href": "#/doc/templates/docs/class-diagram.md"} in documents["children"]


def test_every_gate_and_standard_is_in_the_map():
    labels = " ".join(n["label"] for n in walk(DATA["map"]))
    for gate in SPEC["gates"]:
        assert f"Gate {gate['id']}" in labels
    for standard in SPEC["standards"]:
        assert standard["name"] in labels


def test_every_link_leads_to_a_page_and_heading_that_exist():
    routes = {route: path for path, route in bk.ROUTES.items()}
    links = [n["href"] for n in walk(DATA["map"]) if n.get("href")]
    links += [s["href"] for s in DATA["sections"]] + [c["href"] for c in DATA["cards"]]
    assert links
    for link in links:
        route, _, anchor = link.partition("::")
        path = routes.get(route) or route.removeprefix("#/doc/")
        text = (ROOT / path).read_text(encoding="utf-8")
        if anchor:
            assert anchor in {bk.slugify(h) for h in re.findall(r"^#{2,3} (.+)$", text, re.M)}, link


def test_cards_repeat_the_spec():
    cards = {c["question"]: c["answer"] for c in DATA["cards"]}
    assert cards["What is the goal of P2 (Queries)?"] == SPEC["phases"][1]["goal"]
    assert cards["What does the developer check at G5, after P8 (Skeleton and failing tests)?"].splitlines()[-1] == "- All tests fail"
    assert cards["DevOps: What is the goal of P1 (Discovery)?"] == DEVOPS["phases"][0]["goal"]
    assert "Approve" in cards["What may the AI assistant never do?"]
    assert "UC-001" in cards["What does the ID of a use case look like, and where does it live?"]
    assert len({c["id"] for c in DATA["cards"]}) == len(DATA["cards"])
    assert all(c["answer"].strip() for c in DATA["cards"])


def test_sections_cover_the_site_but_not_history_or_test_data():
    files = {s["file"] for s in DATA["sections"]}
    assert {"SDLC.md", "STANDARDS.md", "spec/steps.md", "spec/devops-steps.md", "profiles/devops.md", "templates/docs/bugs.md", "templates/devops/docs/monitoring.md"} <= files
    assert not {"HISTORY.md", "README.md"} & files
    assert not any(f.startswith("tools/") for f in files)


def test_only_approved_and_current_sketchnotes_are_shown(tmp_path):
    (tmp_path / "sketchnotes").mkdir()
    (tmp_path / "SDLC.md").write_text("# H\n\n## 2. Pipeline\n\nTen phases.\n")
    svg = tmp_path / "sketchnotes" / "a.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><title>T</title><desc>D</desc></svg>')
    bk.dk.record_sources(tmp_path, "sketchnotes/a.svg", ["SDLC.md#2-pipeline"])
    assert bk.sketchnotes(tmp_path) == []
    bk.dk.record_approval(tmp_path, "sketchnotes/a.svg", "Dana")
    assert bk.sketchnotes(tmp_path) == [{"file": "sketchnotes/a.svg", "title": "T", "text": "D"}]
    (tmp_path / "SDLC.md").write_text("# H\n\n## 2. Pipeline\n\nEleven phases.\n")
    assert bk.sketchnotes(tmp_path) == []
