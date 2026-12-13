"""Evaluate route relevance and the precision of evidence and user constraints."""

import json
from pathlib import Path

import pytest

from aii_skills.catalog import Catalog
from aii_skills.routing import RouteFilters, qualification

CASES = Path(__file__).with_name("fixtures") / "routing.json"
COVERAGE = Path(__file__).with_name("fixtures") / "skill-routing-coverage.json"
SKILL_CASES = json.loads(COVERAGE.read_text(encoding="utf-8"))


def test_skill_cases_cover_all_catalog_entries():
    expected = {row["skill"] for row in SKILL_CASES}
    assert len(expected) == len(SKILL_CASES)
    assert expected == set(Catalog().by_id)


@pytest.mark.parametrize("case", SKILL_CASES, ids=[row["skill"] for row in SKILL_CASES])
def test_skill_intent_and_boundary(case):
    catalog = Catalog()

    def rank(prompt, **constraints):
        results = catalog.route(
            prompt, None, len(catalog.skills), filters=RouteFilters(kind="skills", **constraints)
        )
        return [result["match"]["id"] for result in results]

    skill = case["skill"]
    assert rank(case["prompt"])[0] == skill
    if nearby := case.get("nearby"):
        assert rank(case["nearby_prompt"])[0] == nearby
    else:
        assert skill not in rank(case["prompt"], **case["filters"])


@pytest.mark.parametrize(
    ("outcomes", "expected"),
    [
        ([], "reference"),
        (["pass"], "pass"),
        (["pass", "unavailable"], "unavailable"),
        (["pass", "unavailable", "fail"], "fail"),
    ],
)
def test_route_qualification_prefers_negative_and_unavailable_evidence(outcomes, expected):
    assert qualification(outcomes) == expected


def test_independent_routing_cases():
    catalog = Catalog()
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    assert len(cases) >= 40
    misses = []
    for case in cases:
        filters = RouteFilters(
            **{
                key: case[key]
                for key in ("kind", "pack", "audience", "minutes", "runtime")
                if key in case
            }
        )
        results = catalog.route(
            case["prompt"], case.get("category"), 3, filters=filters, explain=True
        )
        predictions = [item["match"].get("route_id", item["match"]["id"]) for item in results]
        if not case["expect"]:
            assert not predictions, (case["prompt"], predictions)
        elif not set(predictions).intersection(case["expect"]):
            misses.append((case["prompt"], predictions))
        for result in results:
            assert result["explanation"]["terms"]
            match = result["match"]
            if result["type"] == "repository":
                assert filters.allows(match)
            elif filters.uses_profile:
                assert match["routes"] and all(filters.allows(row) for row in match["routes"])
    assert len(misses) <= len(cases) // 10, misses


def test_route_evidence_stays_with_the_executed_profile():
    catalog = Catalog()
    qualified = catalog.show("ailm-offline-g2p")
    connected = catalog.show("ailm-connected-trace")
    assert qualified["qualification"] == "pass"
    assert qualified["evidence"] == ["ailm-public-quickstart"]
    assert qualified["revision"] == qualified["runs"][0]["revision"]
    assert connected["qualification"] == "reference"
    assert connected["runs"] == []

    profile = catalog.profiles_by_id["ailm-offline-g2p"]
    profile["revision"] = "0" * 40
    with pytest.raises(ValueError, match="evidence does not bind"):
        catalog.verify()
