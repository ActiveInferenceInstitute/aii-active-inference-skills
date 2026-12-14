"""Execute the portable worked cases for new model, application, and audit skills."""

import doctest
from pathlib import Path

import pytest

DEFINITIONS = Path(__file__).resolve().parents[1] / "definitions"
CASES = sorted(DEFINITIONS.glob("*/*/references/worked-case.md"))


def test_worked_cases_are_present():
    assert len(CASES) >= 12


@pytest.mark.parametrize("path", CASES, ids=[path.parents[1].name for path in CASES])
def test_worked_case(path):
    failures, attempted = doctest.testfile(str(path), module_relative=False, encoding="utf-8")
    assert attempted >= 4
    assert failures == 0
