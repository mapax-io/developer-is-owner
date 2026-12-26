import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import build_steps  # noqa: E402
import dio_knowledge  # noqa: E402


def load():
    return json.loads((ROOT / "spec" / "dio.json").read_text(encoding="utf-8"))


def test_spec_is_valid():
    assert build_steps.validate(load()) == []


def test_devops_spec_is_valid_and_its_playbook_up_to_date():
    spec = build_steps.load("devops.json")
    assert build_steps.validate(spec) == []
    assert (ROOT / "spec" / "devops-steps.md").read_text(encoding="utf-8") == build_steps.render(spec, "devops.json")


def test_devops_spec_takes_what_it_does_not_define_from_dio_json():
    spec, base = build_steps.load("devops.json"), load()
    assert (spec["version"], spec["update"], spec["standards"]) == (base["version"], base["update"], base["standards"])
    assert spec["methods"]["bug"] == base["methods"]["bug"]
    assert spec["methods"]["update"] != base["methods"]["update"]
    assert [p["id"] for p in spec["phases"]] == [f"P{i}" for i in range(1, 11)]
    assert [g["id"] for g in spec["gates"]] == [f"G{i}" for i in range(1, 8)]
    assert [r["ids"] for r in spec["methods"]["update"]["commit_order"]] == [r["ids"] for r in base["methods"]["update"]["commit_order"]]


def test_devops_prompt_profile_and_handbook_follow_the_devops_spec():
    spec = build_steps.load("devops.json")
    prompt = (ROOT / "templates" / "project-instructions-devops.md").read_text(encoding="utf-8")
    steps = dict(re.findall(r"^(\d+)\. (.+)$", prompt, re.M))
    pages = [(ROOT / path).read_text(encoding="utf-8") for path in ("profiles/devops.md", "SDLC.md")]
    for phase in spec["phases"]:
        text = steps[str(phase["order"])]
        assert re.findall(r"Gate (G\d)", text) == ([phase["gate"]] if phase["gate"] else []), phase["id"]
        for page in pages:
            row = next(line for line in page.splitlines() if line.startswith(f"| {phase['order']}. {phase['name']} |"))
            assert (phase["gate"] or "") == (re.findall(r"G\d", row.split("|")[-2]) or [""])[0]
        for out in phase["outputs"]:
            if out["file"].startswith("docs/"):
                assert out["file"].split("UC-xxx")[0] in prompt, out["file"]


def test_combined_gates_cover_every_phase_of_both_parts():
    devops, base = build_steps.load("devops.json"), load()
    for part, spec in (("application", base), ("infrastructure", devops)):
        named = [n for g in devops["combined"]["gates"] for n in re.findall(r"P\d+", g[part])]
        assert named == [p["id"] for p in spec["phases"]]
        for gate in devops["combined"]["gates"]:
            for number in re.findall(r"P\d+", gate[part]):
                phase = next(p for p in spec["phases"] if p["id"] == number)
                assert phase["gate"] in (None, gate["gate"]) and phase["name"] in gate[part]


def test_every_devops_diagram_is_named_in_spec_prompt_and_profile():
    """The gap checker, the steps, the prompt and the profile ask for the same system diagrams."""
    spec = build_steps.load("devops.json")
    prompt = (ROOT / "templates" / "project-instructions-devops.md").read_text(encoding="utf-8")
    profile = (ROOT / "profiles" / "devops.md").read_text(encoding="utf-8")
    for file, names in dio_knowledge.DIAGRAMS.items():
        phase = next(p for p in spec["phases"] if any(o["file"] == file for o in p["outputs"]))
        for name in names:
            assert name in " ".join(phase["steps"]), name
            assert name in prompt, name
            assert re.search(rf"\| {name} \|.*\| {phase['order']}, {file.removeprefix('docs/')} \|", profile), name


def test_devops_prompt_has_no_software_words():
    text = (ROOT / "templates" / "project-instructions-devops.md").read_text(encoding="utf-8").split("```markdown")[1].lower()
    for word in ("class diagram", "factory", "dto", "interface.method", "user stor", "class-diagram"):
        assert word not in text


def test_ci_template_does_not_use_a_hijacked_scanner():
    text = (ROOT / "templates/.github/workflows/dio-checks.yml").read_text(encoding="utf-8")
    assert re.search(r"aquasecurity/trivy-action@[0-9a-f]{40} # v", text)


def test_steps_md_is_up_to_date():
    assert (ROOT / "spec" / "steps.md").read_text(encoding="utf-8") == build_steps.render(load())


def test_every_phase_has_standards_and_ten_phases():
    spec = load()
    assert [p["id"] for p in spec["phases"]] == [f"P{i}" for i in range(1, 11)]
    assert all(p["standards"] for p in spec["phases"])


def test_seven_gates_all_approved_by_developer():
    spec = load()
    assert [g["id"] for g in spec["gates"]] == [f"G{i}" for i in range(1, 8)]
    assert {g["approver"] for g in spec["gates"]} == {"developer"}


def test_unknown_standard_is_reported():
    spec = copy.deepcopy(load())
    spec["phases"][0]["standards"][0]["standard"] = "NOPE"
    assert any("unknown standard 'NOPE'" in e for e in build_steps.validate(spec))


def test_missing_template_is_reported():
    spec = copy.deepcopy(load())
    spec["phases"][0]["outputs"][0]["template"] = "templates/docs/missing.md"
    assert any("template not found" in e for e in build_steps.validate(spec))


def test_unknown_gate_is_reported():
    spec = copy.deepcopy(load())
    spec["phases"][0]["gate"] = "G9"
    assert any("unknown gate" in e for e in build_steps.validate(spec))


def test_phase_order_must_be_sequential():
    spec = copy.deepcopy(load())
    spec["phases"][1]["order"] = 7
    assert any("phase order" in e for e in build_steps.validate(spec))


def test_llms_txt_links_the_spec():
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert text.startswith("# Developer is Owner")
    for path in ("spec/dio.json", "spec/steps.md", "spec/devops.json", "spec/devops-steps.md", "SDLC.md", "STANDARDS.md"):
        assert path in text


def newest_update():
    history = (ROOT / "HISTORY.md").read_text(encoding="utf-8")
    heading = next(line for line in history.splitlines() if line.startswith("## U-"))
    return heading.removeprefix("## ").rsplit(" · ", 1)[0]


def test_version_matches_newest_history_entry():
    spec = load()
    assert spec["update"] == newest_update()
    for path in ("SDLC.md", "spec/steps.md", "spec/devops-steps.md"):
        assert f"**Version:** {spec['version']} · {spec['update']}\n" in (ROOT / path).read_text(encoding="utf-8")


def test_prompt_names_the_version():
    spec = load()
    number = spec["update"].split(" · ")[0]
    for name in ("project-instructions.md", "project-instructions-devops.md"):
        text = (ROOT / "templates" / name).read_text(encoding="utf-8")
        assert f"- DIO version: {spec['version']} ({number})." in text


def test_newest_release_notes_match_the_version():
    spec = load()
    number, date = spec["update"].split(" · ")
    text = (ROOT / "RELEASES.md").read_text(encoding="utf-8")
    newest = text[text.index("\n## v") + 1:].split("\n## ")[0]
    assert newest.startswith(f"## {spec['version']} · {date}\n")
    assert re.search(rf"\*\*Updates:\*\* (U-\d+ to )?{number}\.", newest)


def test_version_must_be_a_release_version():
    for bad in ("U-010", "1.0.0", "v1.0", "v01.0.0"):
        spec = copy.deepcopy(load())
        spec["version"] = bad
        assert any("not a release version" in e for e in build_steps.validate(spec)), bad


def test_commit_order_starts_with_design_then_infrastructure():
    order = load()["methods"]["update"]["commit_order"]
    assert [row["ids"] for row in order[:4]] == ["[DESIGN]", "[INFRA]", "[DESIGN]", "[UC-001]"]
    handbook = (ROOT / "SDLC.md").read_text(encoding="utf-8")
    for i, row in enumerate(order, 1):
        assert f"| {i} | {row['commits'].split(',')[0]}" in handbook
        assert f"| {row['says']} |" in handbook


def test_commit_order_row_missing_key_is_reported():
    spec = copy.deepcopy(load())
    del spec["methods"]["update"]["commit_order"][0]["says"]
    assert any("commit order row 1: missing says" in e for e in build_steps.validate(spec))


def test_knowledge_commands_are_the_same_everywhere():
    for path in ("SDLC.md", "spec/steps.md", "spec/devops-steps.md", "templates/project-instructions.md", "templates/project-instructions-devops.md"):
        text = (ROOT / path).read_text(encoding="utf-8")
        for command in ("search <words>", "impact <", "gaps`" if not path.startswith("spec/") else "dio_knowledge.py gaps"):
            assert command in text, f"{path} does not mention {command}"


def test_adoption_guides_name_both_tools():
    for path in ("README.md", "assets/app.js", "templates/.github/workflows/dio-checks.yml"):
        text = (ROOT / path).read_text(encoding="utf-8")
        assert "tools/dio_check.py" in text and "tools/dio_knowledge.py" in text, path
    for path in ("README.md", "assets/app.js"):
        assert "tools/dio_view.html" in (ROOT / path).read_text(encoding="utf-8"), path
