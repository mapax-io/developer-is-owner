import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dio_check as dc  # noqa: E402

HISTORY_OK = """# Update history

```markdown
## U-<n> · <YYYY-MM-DD> · Commit #<N>
```

## U-003 · 2027-01-03 · Commit #5

## U-002 · 2027-01-02 · Commit #2

## U-001 · 2027-01-01 · Commit #1
"""


@pytest.mark.parametrize(
    "msg, num, ids",
    [
        ("#1 [DESIGN] Adopt DIO", 1, ["DESIGN"]),
        ("#27 [UC-004, CR-002] Add date filter\n\nbody", 27, ["UC-004", "CR-002"]),
        ("#9 [UC-003, BUG-005] Fix crash", 9, ["UC-003", "BUG-005"]),
    ],
)
def test_parse_message__valid(msg, num, ids):
    assert dc.parse_message(msg) == (num, ids)


@pytest.mark.parametrize(
    "msg",
    ["Add thing", "#0 [DESIGN] x", "#3 [uc-001] x", "#3 [UC-1] x", "#3 [UC-001,UC-002] x", "#3 [UC-001]", ""],
)
def test_parse_message__invalid(msg):
    with pytest.raises(dc.DioError):
        dc.parse_message(msg)


def test_parse_history__skips_fenced_template():
    entries = dc.parse_history(HISTORY_OK)
    assert [(e.update, e.commit) for e in entries] == [(3, 5), (2, 2), (1, 1)]


def test_parse_history__bad_heading():
    with pytest.raises(dc.DioError):
        dc.parse_history("## U-001 - 2027-01-01 - Commit 1\n")


def test_check_history__ok():
    dc.check_history(dc.parse_history(HISTORY_OK))


def test_check_history__gap_in_updates():
    text = "## U-003 · 2027-01-03 · Commit #3\n## U-001 · 2027-01-01 · Commit #1\n"
    with pytest.raises(dc.DioError, match="U-003 must follow U-001"):
        dc.check_history(dc.parse_history(text))


def test_check_history__oldest_first_rejected():
    text = "## U-001 · 2027-01-01 · Commit #1\n## U-002 · 2027-01-02 · Commit #2\n"
    with pytest.raises(dc.DioError):
        dc.check_history(dc.parse_history(text))


def test_check_history__commit_reused():
    text = "## U-002 · 2027-01-02 · Commit #1\n## U-001 · 2027-01-01 · Commit #1\n"
    with pytest.raises(dc.DioError, match="greater than"):
        dc.check_history(dc.parse_history(text))


def test_check_history__empty():
    with pytest.raises(dc.DioError):
        dc.check_history([])


def test_check_top_entry__mismatch():
    with pytest.raises(dc.DioError, match="expected #6"):
        dc.check_top_entry(dc.parse_history(HISTORY_OK), 6)


def test_check_next_number():
    base = ["#2 [DESIGN] b", "Merge branch x", "#1 [DESIGN] a"]
    dc.check_next_number(3, base)
    with pytest.raises(dc.DioError, match="should be #3"):
        dc.check_next_number(4, base)


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/HISTORY.md").write_text("## U-001 · 2027-01-01 · Commit #1\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "#1 [DESIGN] Adopt DIO")
    return tmp_path


def test_run__head_passes(repo):
    assert dc.run(["--repo", str(repo)]) == []


def test_run__history_not_changed(repo):
    (repo / "x.txt").write_text("x")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "#2 [DESIGN] Add x")
    problems = dc.run(["--repo", str(repo)])
    assert any("expected #2" in p for p in problems)
    assert any("does not change docs/HISTORY.md" in p for p in problems)


def test_run__numbering_against_base(repo):
    _git(repo, "branch", "base")
    (repo / "docs/HISTORY.md").write_text(
        "## U-002 · 2027-01-02 · Commit #3\n\n## U-001 · 2027-01-01 · Commit #1\n"
    )
    _git(repo, "commit", "-qam", "#3 [UC-001] Skip a number")
    problems = dc.run(["--repo", str(repo), "--base", "base"])
    assert problems == ["commit number #3 should be #2 (highest on base + 1)"]


def test_run__message_file(repo, tmp_path_factory):
    msg = tmp_path_factory.mktemp("m") / "MSG"
    msg.write_text("bad message")
    assert "does not match" in dc.run(["--repo", str(repo), "--message-file", str(msg)])[0]
