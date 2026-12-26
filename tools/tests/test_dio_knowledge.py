import csv
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import dio_knowledge as dk  # noqa: E402

SAMPLE = Path(__file__).resolve().parent / "sample"


def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, **kw)


def commit(repo, message):
    git(repo, "add", "-A")
    git(repo, "-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-F", "-", input=message)


def commit_sample(source, root):
    shutil.copytree(source, root)
    messages = (root / "commits.txt").read_text().split("===\n")
    (root / "commits.txt").unlink()
    git(root.parent, "init", "-q", str(root))
    for message in messages:
        commit(root, message)
    return root


@pytest.fixture(scope="session")
def committed_sample(tmp_path_factory):
    return commit_sample(SAMPLE, tmp_path_factory.mktemp("sample") / "library")


@pytest.fixture(scope="session")
def committed_devops(tmp_path_factory):
    return commit_sample(SAMPLE.with_name("sample-devops"), tmp_path_factory.mktemp("sample") / "platform")


@pytest.fixture
def devops(committed_devops, tmp_path):
    """The sample DevOps project with its commits, as a copy each test may change."""
    return Path(shutil.copytree(committed_devops, tmp_path / "platform"))


@pytest.fixture
def repo(committed_sample, tmp_path):
    """The sample project with its commits, as a copy each test may change."""
    return Path(shutil.copytree(committed_sample, tmp_path / "library"))


def edit(repo, file, old, new):
    path = repo / file
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new))


def gaps(repo):
    return [message for message, _where in dk.find_gaps(dk.build(repo))]


def ids(groups, kind):
    return [item for item, _title, _where in groups.get(kind, [])]


# --- build -------------------------------------------------------------------

def test_build_finds_every_kind_of_item(repo):
    db = dk.build(repo)
    counts = dict(db.execute("SELECT kind, count(*) FROM item GROUP BY kind"))
    assert counts == {
        "requirement": 3, "query": 1, "story": 2, "use case": 2, "entity": 3, "step": 21, "class": 11,
        "method": 9, "test": 10, "commit": 6, "update": 6,
    }


def test_build_links_steps_to_methods_by_message_number(repo):
    rows = dk.build(repo).execute("SELECT dst FROM link WHERE src='UC-001 step 7' AND rel='calls'").fetchall()
    assert rows == [("ILoanRepository.add",)]


def test_build_same_test_name_prefix_is_resolved_by_use_case(repo):
    db = dk.build(repo)
    assert db.execute("SELECT dst FROM link WHERE src='test_get__not_found' AND rel='tests'").fetchall() == [("IMemberRepository.get",)]


def test_build_passes_all_means_every_test_of_the_use_case(repo):
    rows = dk.build(repo).execute("SELECT dst FROM link WHERE src='#5' AND rel='passes'").fetchall()
    assert len(rows) == 6


def test_build_writes_a_database_git_ignores_and_can_rebuild(repo):
    dk.build(repo)
    dk.build(repo)
    assert (repo / ".dio" / "knowledge.db").exists()
    assert git(repo, "status", "--porcelain").stdout == ""


def test_build_unedited_templates_give_no_items_and_no_gaps(tmp_path):
    shutil.copytree(TOOLS.parent / "templates" / "docs", tmp_path / "docs")
    db = dk.build(tmp_path)
    assert db.execute("SELECT id FROM item").fetchall() == []
    assert dk.find_gaps(db) == []


def test_build_example_documents_outside_docs_are_searched_but_are_not_items(repo):
    shutil.copytree(TOOLS.parent / "templates" / "docs", repo / "templates" / "docs")
    db = dk.build(repo)
    assert db.execute("SELECT count(*) FROM item WHERE id='IExampleService'").fetchone() == (0,)
    assert any(hit.file.startswith("templates/") for hit in dk.search(db, "IExampleService"))


def test_build_file_ignored_by_git_is_left_out(repo):
    (repo / ".gitignore").write_text("private.md\n")
    (repo / "private.md").write_text("# Zebra\n")
    assert dk.search(dk.build(repo), "zebra") == []


# --- search ------------------------------------------------------------------

def test_search_finds_section_with_file_and_line(repo):
    hit = next(h for h in dk.search(dk.build(repo), "already lent") if h.file == "docs/use-cases.md")
    assert hit.heading == "UC-001: Borrow a book"
    assert (repo / hit.file).read_text().splitlines()[hit.line - 1] == "## UC-001: Borrow a book"


def test_search_finds_commit_messages(repo):
    assert ("git", "#5 [UC-001] Implement borrowing") in [(h.file, h.heading) for h in dk.search(dk.build(repo), "implement borrowing")]


@pytest.mark.parametrize("words", ["", "  ", "-", '"', "AND", "lent)", "a:b*", "UC-001"])
def test_search_any_input_is_safe(repo, words):
    dk.search(dk.build(repo), words)


def test_search_respects_limit(repo):
    assert len(dk.search(dk.build(repo), "loan", limit=2)) == 2


# --- impact ------------------------------------------------------------------

def test_impact_method_names_use_cases_requirements_tests_classes_and_commits(repo):
    found = dk.impact(dk.build(repo), "IBookRepository.get")
    assert ids(found, "use case") == ["UC-001"]
    assert ids(found, "requirement") == ["REQ-001"]
    assert ids(found, "test") == ["test_get__normal"]
    assert ids(found, "class") == ["IBookRepository", "LoanService"]
    assert ids(found, "commit") == ["#5"]


def test_impact_shared_method_reaches_every_commit_that_edited_it(repo):
    assert ids(dk.impact(dk.build(repo), "ILoanService.borrow"), "commit") == ["#5", "#6"]


def test_impact_requirement_walks_down_to_methods_and_tests(repo):
    found = dk.impact(dk.build(repo), "req-002")
    assert ids(found, "story") == ["US-002"]
    assert ids(found, "use case") == ["UC-002"]
    assert "ILoanRepository.list_open" in ids(found, "method")
    assert "IBookRepository.get" not in ids(found, "method")
    assert "test_get__not_found" in ids(found, "test")


def test_impact_entity_reaches_the_use_cases_that_touch_it(repo):
    assert ids(dk.impact(dk.build(repo), "loan"), "use case") == ["UC-001", "UC-002"]


def test_impact_class_covers_all_its_methods(repo):
    found = dk.impact(dk.build(repo), "ILoanRepository")
    assert ids(found, "use case") == ["UC-001", "UC-002"]
    assert ids(found, "method") == ["ILoanRepository.add", "ILoanRepository.list_open"]


def test_impact_unknown_item_suggests_close_names(repo):
    with pytest.raises(dk.KnowledgeError, match="IBookRepository.get"):
        dk.impact(dk.build(repo), "IBookRepo")


def test_impact_short_method_name_must_be_unambiguous(repo):
    db = dk.build(repo)
    assert ids(dk.impact(db, "list_open"), "use case") == ["UC-002"]
    with pytest.raises(dk.KnowledgeError, match="several"):
        dk.impact(db, "get")


# --- gaps --------------------------------------------------------------------

def test_gaps_complete_project_has_none(repo):
    assert gaps(repo) == []


@pytest.mark.parametrize(
    "file, old, new, expected",
    [
        ("docs/user-stories.md", "REQ-002", "REQ-001", "REQ-002 is covered by no user story"),
        ("docs/use-cases.md", "US-002, REQ-002", "REQ-002", "US-002 is covered by no use case"),
        ("docs/use-cases.md", "US-002, REQ-002", "US-002, REQ-009", "REQ-009 is named but not defined"),
        ("docs/class-diagram.md", "Lets the implementation be swapped without changing its callers", "", "LoanServiceFactory has no justification from the developer"),
        ("docs/class-diagram.md", "| IBookRepository.get(id: str) -> Book | none | UC-001 step 3 |\n", "", "UC-001 step 3 calls IBookRepository.get, which is not in the method trace"),
        ("docs/traceability.md", ", test_add__normal", "", "ILoanRepository.add has no test"),
        ("docs/traceability.md", ", test_list_open__normal", "", "#6 passes test_list_open__normal, which is not in traceability.md"),
        ("docs/sequence/UC-002.md", "S->>M: get", "S->>B: get", "IMemberRepository.get comes from no sequence step"),
    ],
)
def test_gaps_reports_planted_gap(repo, file, old, new, expected):
    edit(repo, file, old, new)
    assert expected in gaps(repo)


def test_gaps_use_case_without_sequence_diagram(repo):
    (repo / "docs/sequence/UC-002.md").unlink()
    assert "UC-002 has no sequence diagram" in gaps(repo)


def test_gaps_method_never_filled(repo):
    edit(repo, "docs/class-diagram.md", "| LoanServiceFactory.create()", "| LoanServiceFactory.close() -> None | none | Module structure |\n| LoanServiceFactory.create()")
    assert "LoanServiceFactory.close is not filled in by any commit" in gaps(repo)


def test_gaps_commit_naming_unknown_method(repo):
    commit(repo, "#7 [UC-001] Edit\n\nFills: none\nChanges: ILoanService.lend\nPasses: none\n")
    assert "#7 names ILoanService.lend, which is not in the method trace" in gaps(repo)


def test_gaps_ambiguous_test_is_reported_not_guessed(repo):
    edit(repo, "docs/sequence/UC-001.md", "    S->>L: add(loan: Loan)", "    S->>L: add(loan: Loan)\n    S->>M: get(id: str)")
    edit(repo, "docs/sequence/UC-001.md", "  participant L as", "  participant M as IMemberRepository\n  participant L as")
    assert "test_get__normal could test IBookRepository.get or IMemberRepository.get" in gaps(repo)


def test_gaps_unreadable_row_names_file_and_line(repo):
    edit(repo, "docs/requirements.md", "| Won't | Librarian |", "| Won't |")
    found = dk.find_gaps(dk.build(repo))
    assert ("row has 7 cells, its table has 8", "docs/requirements.md:7") in found


def test_gaps_method_row_without_a_method_is_reported_not_a_crash(repo):
    edit(repo, "docs/class-diagram.md", "| LoanServiceFactory.create() -> ILoanService |", "| |")
    edit(repo, "docs/sequence/UC-001.md", "B-->>S: Book", "S->>B: -")
    found = gaps(repo)
    assert any("is not a method such as" in g for g in found)
    assert "UC-001 step 4 calls IBookRepository., which is not in the method trace" in found


def test_gaps_early_phases_do_not_report_later_artifacts(tmp_path):
    (tmp_path / "docs").mkdir()
    shutil.copy(SAMPLE / "docs/requirements.md", tmp_path / "docs")
    assert dk.find_gaps(dk.build(tmp_path)) == []


# --- command line ------------------------------------------------------------

def test_main_gaps_warns_and_strict_fails(repo, capsys):
    edit(repo, "docs/user-stories.md", "REQ-002", "REQ-001")
    assert dk.main(["--repo", str(repo), "gaps"]) == 0
    assert "REQ-002 is covered by no user story" in capsys.readouterr().out
    assert dk.main(["--repo", str(repo), "gaps", "--strict"]) == 1


def test_main_impact_json(repo, capsys):
    assert dk.main(["--repo", str(repo), "impact", "UC-001", "--json"]) == 0
    assert "method" in json.loads(capsys.readouterr().out)


def test_main_unknown_item_fails_with_message(repo, capsys):
    assert dk.main(["--repo", str(repo), "impact", "NOPE-1"]) == 1
    assert "NOPE-1" in capsys.readouterr().err


def test_main_search_and_build(repo, capsys):
    assert dk.main(["--repo", str(repo), "build"]) == 0
    assert dk.main(["--repo", str(repo), "search", "borrow", "book"]) == 0
    assert "docs/use-cases.md:" in capsys.readouterr().out


# --- mind map ----------------------------------------------------------------


def labels(node):
    return [child["label"] for child in node["children"]]


def child(node, start):
    return next(c for c in node["children"] if c["label"].startswith(start))


def test_map_overview_goes_from_requirement_to_story_to_use_case(repo):
    tree = dk.mind_map(dk.build(repo))
    requirements = child(tree, "Requirements")
    assert labels(requirements) == ["REQ-001 Borrow a book", "REQ-002 List loans", "REQ-003 Print loans (not planned)"]
    assert labels(child(requirements, "REQ-001")) == ["US-001 Borrow a book"]
    assert labels(child(child(requirements, "REQ-001"), "US-001")) == ["UC-001 Borrow a book"]
    assert labels(child(tree, "Queries")) == ["Q-001"]


def test_map_overview_keeps_stories_and_use_cases_nothing_covers(repo):
    edit(repo, "docs/user-stories.md", "**Covers:** REQ-002", "**Covers:**")
    edit(repo, "docs/use-cases.md", "US-002, REQ-002", "")
    tree = dk.mind_map(dk.build(repo))
    assert labels(child(tree, "Not connected")) == ["UC-002 List my loans", "US-002 See my loans"]


def test_map_use_case_goes_from_step_to_method_to_test(repo):
    tree = dk.mind_map(dk.build(repo), "UC-001")
    assert tree["label"] == "UC-001 Borrow a book"
    assert labels(tree) == ["Covers", "Data", "Steps", "Other methods", "Commits"]
    step = child(child(tree, "Steps"), "7 ")
    assert labels(step) == ["ILoanRepository.add"]
    assert labels(step["children"][0]) == ["test_add__normal"]
    assert labels(child(tree, "Commits")) == ["#3 Failing tests for Borrow a book", "#5 Implement borrowing"]


def test_map_other_items_show_what_they_are_linked_to(repo):
    tree = dk.mind_map(dk.build(repo), "loan")
    assert labels(child(tree, "Use cases")) == ["UC-001 Borrow a book", "UC-002 List my loans"]


# --- flashcards --------------------------------------------------------------


def cards(repo):
    return {c.question: c.answer for c in dk.flashcards(dk.build(repo))}


def test_cards_repeat_facts_from_the_documents(repo):
    found = cards(repo)
    assert found["What must be true for REQ-001 (Borrow a book)?"] == "The system shall lend an available book to a member."
    assert found["How do we know that REQ-001 (Borrow a book) is met?"] == "A loan exists after borrowing"
    assert found["UC-001 (Borrow a book): what happens in E1, book already lent?"] == "the system refuses and names the due date"
    assert found["What are the steps of UC-001 (Borrow a book)?"] == "1. The member asks to borrow a book.\n2. The system records the loan."
    assert found["Q-001: May a member borrow a book that is already lent?"] == "No, show a refusal."
    assert found["Who may see loan, and how is it classified?"] == "Classification: confidential · Access policy: the member and librarians"
    assert found["Why does LoanServiceFactory exist?"] == "Lets the implementation be swapped without changing its callers"
    assert found["What can ILoanService.borrow raise?"] == "AlreadyLentError"


def test_cards_leave_out_retired_requirements_and_empty_facts(repo):
    found = cards(repo)
    assert not any("REQ-003" in q for q in found)
    assert "What can IBookRepository.get raise?" not in found
    assert not any("Router exist" in q for q in found)


def test_cards_read_an_answer_that_wraps_over_lines(repo):
    edit(repo, "docs/queries.md", "No, show a refusal.", "No, show a refusal\n  and the due date.")
    assert cards(repo)["Q-001: May a member borrow a book that is already lent?"] == "No, show a refusal and the due date."


def test_cards_id_changes_only_when_the_fact_changes(repo):
    before = {c.id for c in dk.flashcards(dk.build(repo))}
    edit(repo, "docs/use-cases.md", "names the due date", "names the borrower")
    after = {c.id for c in dk.flashcards(dk.build(repo))}
    assert len(before) == len(after) and len(before - after) == 1


def test_cards_unedited_templates_give_none(tmp_path):
    shutil.copytree(TOOLS.parent / "templates" / "docs", tmp_path / "docs")
    assert dk.flashcards(dk.build(tmp_path)) == []


# --- offline page ------------------------------------------------------------


def page_data(html):
    return json.loads(html.split('<script type="application/json" id="data">')[1].split("</script>")[0])


def test_view_page_holds_everything_and_needs_no_network(repo):
    html = dk.page(dk.build(repo), "library")
    data = page_data(html)
    assert set(data) == {"name", "items", "sections", "overview", "maps", "cards", "gaps"}
    assert "UC-001" in data["maps"] and data["items"]["UC-001"]["affects"]["requirement"] == ["REQ-001"]
    assert "http://" not in html.replace("http://www.w3.org", "") and "https://" not in html
    assert "default-src 'none'" in html


def test_view_text_cannot_end_the_script_or_become_html(repo):
    edit(repo, "docs/queries.md", "No, show a refusal.", "No </script><img src=x onerror=alert(1)>")
    html = dk.page(dk.build(repo), "</title><b>")
    assert "<img" not in html and "</title><b>" not in html
    assert any("</script><img" in c["answer"] for c in page_data(html)["cards"])


def test_view_leaves_out_security_documents_unless_asked(repo):
    (repo / "docs/security").mkdir()
    (repo / "docs/security/risk-register.md").write_text("# Risks\n\nzebra\n")
    (repo / "docs/security/incidents.md").write_text("# Incidents\n\n## INC-001: Giraffe leak\n\n- **Follow-up:** BUG-009\n")
    db = dk.build(repo)
    html = dk.page(db, "library")
    assert "zebra" not in html and "Giraffe" not in html and "docs/security/" not in html and "INC-001" not in html
    full = dk.page(db, "library", security=True)
    assert "zebra" in full and "Giraffe" in full


def test_main_map_cards_and_view(repo, capsys):
    assert dk.main(["--repo", str(repo), "map", "UC-001"]) == 0
    assert "    7 add(loan: Loan)\n      ILoanRepository.add\n        test_add__normal\n" in capsys.readouterr().out
    assert dk.main(["--repo", str(repo), "map", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["children"]
    assert dk.main(["--repo", str(repo), "cards", "--csv"]) == 0
    rows = list(csv.reader(io.StringIO(capsys.readouterr().out)))
    assert ["What can ILoanService.borrow raise?", "AlreadyLentError", "method"] in rows
    assert dk.main(["--repo", str(repo), "view"]) == 0
    assert (repo / ".dio" / "knowledge.html").exists()
    assert git(repo, "status", "--porcelain").stdout == ""


# --- sketchnotes -------------------------------------------------------------

DRAWING = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>Borrowing</title><desc>One page</desc><text>Ask the marmot</text></svg>\n'
SOURCES = ["docs/use-cases.md#UC-001", "docs/sequence/UC-001.md"]


@pytest.fixture
def sketch(repo):
    path = repo / "docs/sketchnotes/UC-001.svg"
    path.parent.mkdir()
    path.write_text(DRAWING)
    return path


def stamp(repo, *args):
    return dk.main(["--repo", str(repo), "sketchnote", "docs/sketchnotes/UC-001.svg", *args])


def sketch_gaps(repo):
    return [g for g in gaps(repo) if "sketchnote" in g]


def test_sketchnote_without_sources_is_a_gap(repo, sketch):
    assert sketch_gaps(repo) == ["sketchnote UC-001.svg does not say what it was drawn from"]


def test_sketchnote_waits_for_approval_then_counts(repo, sketch):
    assert stamp(repo, "--from", *SOURCES) == 0
    assert sketch_gaps(repo) == ["sketchnote UC-001.svg is waiting for the developer's approval"]
    assert stamp(repo, "--approved-by", "Dana") == 0
    assert sketch_gaps(repo) == []
    assert "Ask the marmot" in sketch.read_text()


def test_sketchnote_is_out_of_date_when_its_source_changes(repo, sketch):
    stamp(repo, "--from", *SOURCES)
    stamp(repo, "--approved-by", "Dana")
    edit(repo, "docs/use-cases.md", "lists every open loan", "lists every loan")  # UC-002, not a source
    assert sketch_gaps(repo) == []
    edit(repo, "docs/use-cases.md", "names the due date", "names the borrower")
    assert sketch_gaps(repo) == ["sketchnote UC-001.svg is out of date: docs/use-cases.md#UC-001 has changed"]


def test_sketchnote_changed_after_approval_needs_approval_again(repo, sketch):
    stamp(repo, "--from", *SOURCES)
    stamp(repo, "--approved-by", "Dana")
    edit(repo, "docs/sketchnotes/UC-001.svg", "marmot", "otter")
    assert sketch_gaps(repo) == ["sketchnote UC-001.svg was changed after it was approved"]


def test_sketchnote_new_sources_remove_the_approval(repo, sketch):
    stamp(repo, "--from", *SOURCES)
    stamp(repo, "--approved-by", "Dana")
    stamp(repo, "--from", *SOURCES)
    assert sketch_gaps(repo) == ["sketchnote UC-001.svg is waiting for the developer's approval"]


def test_sketchnote_approval_is_refused_when_out_of_date_or_without_sources(repo, sketch, capsys):
    assert stamp(repo, "--approved-by", "Dana") == 1
    stamp(repo, "--from", *SOURCES)
    edit(repo, "docs/use-cases.md", "names the due date", "names the borrower")
    assert stamp(repo, "--approved-by", "Dana") == 1
    assert "has changed" in capsys.readouterr().err


def test_sketchnote_unknown_source_is_refused(repo, sketch, capsys):
    assert stamp(repo, "--from", "docs/use-cases.md#UC-099") == 1
    assert "UC-099" in capsys.readouterr().err


@pytest.mark.parametrize("unsafe", ["<script>x</script>", '<rect onload="x"/>', '<image href="https://example.com/a.png"/>', "<rect>"])
def test_sketchnote_with_script_remote_content_or_broken_xml_is_a_gap(repo, sketch, unsafe):
    sketch.write_text(DRAWING.replace("</svg>", unsafe + "</svg>"))
    assert any("cannot be used" in g for g in sketch_gaps(repo))


def test_sketchnote_is_searchable_linked_and_on_the_page(repo, sketch):
    stamp(repo, "--from", *SOURCES)
    stamp(repo, "--approved-by", "Dana")
    db = dk.build(repo)
    assert [h.file for h in dk.search(db, "marmot")] == ["docs/sketchnotes/UC-001.svg"]
    assert ids(dk.impact(db, "UC-001"), "sketchnote") == ["docs/sketchnotes/UC-001.svg"]
    assert "Sketchnotes" in labels(dk.mind_map(db, "UC-001"))
    item = page_data(dk.page(db, "library"))["items"]["docs/sketchnotes/UC-001.svg"]
    assert item["picture"].startswith("data:image/svg+xml;base64,")


def test_sketchnote_drawn_from_security_documents_stays_off_the_page(repo, sketch):
    (repo / "docs/security").mkdir()
    (repo / "docs/security/risk-register.md").write_text("# Risks\n\nzebra\n")
    stamp(repo, "--from", "docs/security/risk-register.md")
    assert "UC-001.svg" not in dk.page(dk.build(repo), "library")


def test_sketchnote_list_shows_each_state(repo, sketch, capsys):
    stamp(repo, "--from", *SOURCES)
    capsys.readouterr()
    assert dk.main(["--repo", str(repo), "sketchnote"]) == 0
    assert "docs/sketchnotes/UC-001.svg  is waiting for the developer's approval" in capsys.readouterr().out


# --- DevOps projects ---


def test_devops_sample_has_no_gaps(devops):
    assert gaps(devops) == []


@pytest.mark.parametrize("file, old, new, gap", [
    ("docs/decisions.md", "**Chosen by:** Dana", "**Chosen by:** <developer>", "ADR-001 has not been chosen by the developer"),
    ("docs/decisions.md", "- **Chosen by:** Dana\n", "", "ADR-001 has not been chosen by the developer"),
    ("docs/security/measures.md", "test_create__no_public_address", "", "measure 'Private subnet only' has no check"),
    ("docs/monitoring.md", "| Operations |", "| |", "alert 'Target at risk' has no owner"),
    ("docs/monitoring.md", "| Cluster is down |", "| |", "alert 'Target at risk' has no runbook"),
    ("docs/monitoring.md", "| Cluster is down |", "| Other |", "alert Target at risk names the runbook Other, which is not in runbooks.md"),
    ("docs/monitoring.md", "99.5% per month", "", "target 'Availability' has no goal"),
    ("docs/security/measures.md", "REQ-003", "REQ-002", "REQ-003 is answered by no scenario, decision, measure or target"),
    ("docs/architecture.md", "Platform (built, 2026-01-12)", "Platform", "diagram 'Platform' does not say in its title whether it shows today, proposed or built, with a date or version"),
    ("docs/architecture.md", "title: Platform (built, 2026-01-12)", "title: Example, replace", "diagram 'Platform' is still the template's example; draw it or mark it not needed"),
    ("docs/architecture.md", "**Not needed:** Dana agreed", "**Not needed:** <reason>", "diagram 'Data and backups' is neither drawn nor marked not needed"),
    ("docs/architecture.md", "![Failover and recovery (proposed, 2026-01-10)]", "![Failover]", "diagram 'Failover and recovery' does not say in its title whether it shows today, proposed or built, with a date or version"),
    ("docs/module-design.md", "## Diagram: Release pipeline", "## Pipeline", "diagram 'Release pipeline' is missing; draw it or mark it not needed"),
    ("docs/scenarios.md", "**Strict order:** no", "**Strict order:** yes, or the data is lost", "UC-002 has a strict order but no sequence diagram"),
    ("docs/module-design.md", "| UC-002 step 1 |", "| UC-001 step 1 |", "pipeline.rollback comes from no sequence step"),
    ("docs/module-design.md", "| ADR-001 |", "| Other |", "cluster has no justification from the developer"),
    ("docs/module-design.md", "One place for names and tags", "", "naming has no justification from the developer"),
    ("docs/module-design.md", "| pipeline.run(env) | Start | UC-001 step 1 |\n", "", "UC-001 step 1 calls pipeline.run, which is not in the resource trace"),
    ("docs/module-design.md", "network.subnet |", "subnet |", "'subnet' is not a resource such as network.subnet"),
])
def test_devops_gaps(devops, file, old, new, gap):
    edit(devops, file, old, new)
    assert gap in gaps(devops)


def test_devops_documents_without_diagram_headings_have_no_new_gaps(devops):
    """A project that follows v1.2.0 keeps its documents as they are."""
    for file in dk.DIAGRAMS:
        if (devops / file).exists():
            path = devops / file
            path.write_text(re.sub(r"^## Diagram: ", "## ", path.read_text(), flags=re.MULTILINE))
    assert gaps(devops) == []


@pytest.mark.parametrize("file", dk.DIAGRAMS)
def test_devops_templates_have_a_starter_for_every_diagram(file):
    text = (TOOLS.parent / "templates" / "devops" / file).read_text(encoding="utf-8")
    assert sorted(re.findall(r"^## Diagram: (.+)$", text, re.MULTILINE)) == sorted(dk.DIAGRAMS[file])
    assert text.count("title: Example") == text.count("**Not needed:** <") == len(dk.DIAGRAMS[file])


def test_started_architecture_asks_for_every_diagram(tmp_path):
    (tmp_path / "docs").mkdir()
    text = (TOOLS.parent / "templates/devops/docs/architecture.md").read_text(encoding="utf-8")
    (tmp_path / "docs/architecture.md").write_text(text)
    assert gaps(tmp_path) == []
    (tmp_path / "docs/architecture.md").write_text(text.replace("## Environments", "## Environments\n\n| Environment | Purpose |\n| --- | --- |\n| production | Client use |\n"))
    assert len([g for g in gaps(tmp_path) if "still the template's example" in g]) == 4


def test_runbook_is_not_missing_before_any_is_written(devops):
    (devops / "docs/runbooks.md").unlink()
    assert gaps(devops) == []


def test_requirement_is_not_unanswered_before_modules_are_designed(devops):
    for file in ("module-design.md", "traceability.md", "security/measures.md"):
        (devops / "docs" / file).unlink()
    assert not any("REQ-003" in gap for gap in gaps(devops))


def test_impact_follows_decisions_and_modules(devops):
    db = dk.build(devops)
    assert ids(dk.impact(db, "REQ-002"), "decision") == ["ADR-001"]
    assert ids(dk.impact(db, "ADR-001"), "requirement") == ["REQ-002", "REQ-004"]
    assert ids(dk.impact(db, "REQ-001"), "method") == ["cluster.create", "network.create", "network.subnet", "pipeline.run"]
    assert ids(dk.impact(db, "network"), "class") == ["cluster", "pipeline"]
    assert ids(dk.impact(db, "pipeline.rollback"), "use case") == ["UC-002"]  # no sequence diagram


def test_devops_map_and_cards(devops):
    db = dk.build(devops)
    tree = dk.outline(dk.mind_map(db))
    assert "Not connected" not in tree
    assert "REQ-001 Provisioning\n      UC-001 Provision an environment" in tree
    cards = {c.question: c.answer for c in dk.flashcards(db)}
    assert cards["What was chosen in ADR-001 (Platform)?"] == "managed Kubernetes"
    assert "Why was this chosen in ADR-001 (Platform): managed Kubernetes?" in cards


def test_unedited_devops_templates_have_no_gaps(tmp_path):
    root = tmp_path / "new"
    shutil.copytree(TOOLS.parent / "templates" / "docs", root / "docs")
    shutil.copytree(TOOLS.parent / "templates" / "devops" / "docs", root / "docs", dirs_exist_ok=True)
    for name in ("user-stories.md", "use-cases.md", "data-design.md", "class-diagram.md"):
        (root / "docs" / name).unlink()
    assert gaps(root) == []


def test_software_and_devops_documents_work_together(devops):
    """One project with both: a story and use case beside the scenarios, a class beside the modules."""
    docs = devops / "docs"
    edit(devops, "docs/requirements.md", "| REQ-004 |", "| REQ-005 | Search | The system shall find books. | Functional | Must | Client | Found by title | Approved |\n| REQ-004 |")
    (docs / "user-stories.md").write_text("# User stories\n\n## US-001: Search\n\n- **Covers:** REQ-005\n")
    (docs / "use-cases.md").write_text("# Use cases\n\n## UC-002: Search books\n\n- **Covers:** US-001, REQ-005\n")
    (docs / "sequence" / "UC-002.md").write_text(
        "# UC-002\n\n```mermaid\nsequenceDiagram\n  actor User\n  participant Router\n  User->>Router: search(title: str)\n```\n")
    (docs / "class-diagram.md").write_text(
        "# Class diagram\n\n| Class | Kind | Source | Justification (developer) |\n| --- | --- | --- | --- |\n| Router | Class | UC-002 participant Router | not needed |\n\n"
        "| Method | Raises | From |\n| --- | --- | --- |\n| Router.search(title: str) | none | UC-002 step 1 |\n")
    text = (docs / "traceability.md").read_text()
    (docs / "traceability.md").write_text(text + "\n| REQ | US | UC | Methods | Tests | Commits |\n| --- | --- | --- | --- | --- | --- |\n| REQ-005 | US-001 | UC-002 | Router.search | test_search__normal | |\n")
    db = dk.build(devops)
    found = [m for m, _where in dk.find_gaps(db)]
    # only what is really open: the application has no implementation yet, and the tests now linked to methods show the untested ones
    assert "Router.search is not filled in by any commit" in found
    assert not [g for g in found if "covered" in g or "answered" in g or "trace" in g or "REQ-" in g]
    assert "Not connected" not in dk.outline(dk.mind_map(db))
    edit(devops, "docs/scenarios.md", "## UC-001:", "## UC-002:")
    assert any("UC-002 is already defined" in g for g in gaps(devops))
