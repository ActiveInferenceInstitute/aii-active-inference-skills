"""Distinguish questions about shared inputs from independent executions."""

import json
from fractions import Fraction
from pathlib import Path

from aii_skills.catalog import Catalog

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"


def test_review_checks_are_packaged_without_changing_route_qualification():
    catalog = Catalog()
    entries = json.loads((EVIDENCE / "review-runs.json").read_bytes())["runs"]
    packaged = {record["id"]: record for record in catalog.runs}
    for record in entries:
        assert packaged[record["id"]] == record
    profile = catalog.show("ailm-connected-trace")
    assert profile["qualification"] == "reference"
    assert profile["runs"] == []


def test_shared_exercises_have_common_inputs_and_reproduce_the_reported_quantities():
    records = {row["id"]: row for row in Catalog().runs}
    for group in [
        ["maze-weight-control", "source-stream-control", "setup-outcome-control"],
        ["sequential-learning-control", "attribution-count-control"],
    ]:
        assert len({records[key]["skill_id"] for key in group}) == len(group)
        for field in ("command", "revision", "fixture_sha256", "source", "runtime"):
            assert len({records[key][field] for key in group}) == 1

    result = json.loads((EVIDENCE / "controls/claim-observed.json").read_bytes())
    rates = result["citation"]["unequal_trials"]
    gap = Fraction(rates["per_trial"]) - Fraction(rates["per_maze"])
    assert gap == Fraction(str(records["maze-weight-control"]["metrics"]["weight_gap"]))
    assert (
        len(result["provenance"]["streams"]["R17"])
        == records["source-stream-control"]["metrics"]["r17_mentions"]
    )
    decisions = sum(x["meets_threshold"] is not None for x in result["credibility"].values())
    assert decisions == records["setup-outcome-control"]["metrics"]["threshold_decisions"]
    exercise = json.loads((EVIDENCE / "controls/observed.json").read_bytes())
    assert exercise["provenance"] == records["attribution-count-control"]["metrics"]
