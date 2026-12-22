import json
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


@pytest.fixture(scope="session")
def committed_sample(tmp_path_factory):
    root = tmp_path_factory.mktemp("sample") / "library"
    shutil.copytree(SAMPLE, root)
    messages = (root / "commits.txt").read_text().split("===\n")
    (root / "commits.txt").unlink()
    git(root.parent, "init", "-q", str(root))
    for message in messages:
        commit(root, message)
    return root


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
