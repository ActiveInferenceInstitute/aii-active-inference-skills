"""Check review coverage and execute worked cases in the portable references."""

import doctest
import json
import re
from pathlib import Path

import pytest

DEFINITIONS = Path(__file__).resolve().parents[1] / "definitions"
CASES = sorted(
    path
    for path in DEFINITIONS.glob("*/*/references/*.md")
    if "```pycon" in path.read_text(encoding="utf-8")
)


def test_review_covers_each_workflow_once():
    review = (DEFINITIONS / "procedure-review.md").read_text(encoding="utf-8")
    entries = re.findall(r"^\| \[([^]]+)\]\(([^)]+/workflow\.md)\) \|", review, re.MULTILINE)
    expected = []
    for path in DEFINITIONS.glob("*/*/skill.json"):
        skill = json.loads(path.read_bytes())
        assert skill["id"] == path.parent.name
        workflow = path.with_name("workflow.md")
        expected.append((skill["title"], workflow.relative_to(DEFINITIONS).as_posix()))
        for guide in ("README.md", "AGENTS.md"):
            assert "](workflow.md)" in path.with_name(guide).read_text(encoding="utf-8")
    assert sorted(entries) == sorted(expected)


def test_worked_cases_are_present():
    assert len(CASES) >= 13
    assert set(DEFINITIONS.glob("*/*/references/worked-case.md")) <= set(CASES)


@pytest.mark.parametrize("path", CASES, ids=[path.parents[1].name for path in CASES])
def test_worked_case(path):
    failures, attempted = doctest.testfile(str(path), module_relative=False, encoding="utf-8")
    assert attempted >= 4
    assert failures == 0
